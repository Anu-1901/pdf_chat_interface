from pydantic import BaseModel


class DocumentResponse(BaseModel):
    document_id: str
    document_name: str
    pages: int
    chunks: int


class DocumentListItem(BaseModel):
    document_id: str
    document_name: str
    uploaded_at: str
    uploaded_by: str
    size_bytes: int


class UploadResponse(BaseModel):
    uploaded: list[DocumentResponse]
    duplicates: int
    errors: list[str]
