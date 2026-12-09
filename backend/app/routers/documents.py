from __future__ import annotations

import hashlib
import sys
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

_project_root = str(Path(__file__).resolve().parent.parent.parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from pdf_chat import PDFChatError

from backend.app.config import settings
from backend.app.dependencies import require_admin
from backend.app.schemas.documents import (
    DocumentListItem,
    DocumentResponse,
    UploadResponse,
)
from backend.app.services.rag import process_and_store_pdf
from backend.app.services import vector_store
from document_library import connect_library, list_documents, save_documents

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.get("/", response_model=list[DocumentListItem])
async def list_library_documents():
    try:
        docs = list_documents(settings.library_db_path())
        return [
            DocumentListItem(
                document_id=doc.document_id,
                document_name=doc.document_name,
                uploaded_at=doc.uploaded_at,
                uploaded_by=doc.uploaded_by,
                size_bytes=doc.size_bytes,
            )
            for doc in docs
        ]
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The shared PDF library is unavailable.",
        )


@router.post("/", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_documents(
    files: list[UploadFile] = File(...),
    admin: dict = Depends(require_admin),
):
    if not files:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Upload at least one PDF file.",
        )
    if len(files) > 10:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Upload no more than 10 PDFs at a time.",
        )

    uploaded: list[DocumentResponse] = []
    errors: list[str] = []
    duplicates = 0
    username = admin.get("sub", "admin")

    for upload_file in files:
        try:
            pdf_bytes = await upload_file.read()
            result = process_and_store_pdf(
                pdf_bytes,
                upload_file.filename or "uploaded.pdf",
                username,
            )

            uploads_tuple = ((upload_file.filename or "uploaded.pdf", pdf_bytes),)
            try:
                save_documents(
                    settings.library_db_path(),
                    uploads_tuple,
                    username,
                    is_admin=True,
                    max_file_bytes=settings.max_file_bytes(),
                    max_total_bytes=settings.max_total_bytes(),
                )
            except Exception:
                pass

            uploaded.append(DocumentResponse(**result))
        except PDFChatError as exc:
            errors.append(f"{upload_file.filename}: {exc}")
        except Exception:
            errors.append(f"{upload_file.filename}: Processing failed.")

    return UploadResponse(uploaded=uploaded, duplicates=duplicates, errors=errors)


@router.delete("/{document_id}", status_code=status.HTTP_200_OK)
async def delete_document(
    document_id: str,
    admin: dict = Depends(require_admin),
):
    vector_store.delete_document_chunks(document_id)

    db_path = settings.library_db_path()
    try:
        connection = connect_library(db_path)
        try:
            connection.execute(
                "DELETE FROM documents WHERE document_id = ?",
                (document_id,),
            )
            connection.commit()
        finally:
            connection.close()
    except Exception:
        pass

    upload_dir = settings.upload_dir_path()
    if upload_dir.is_dir():
        for pdf_file in upload_dir.iterdir():
            if pdf_file.stem == document_id:
                pdf_file.unlink(missing_ok=True)

    return {"message": "Document deleted."}
