---
name: rag-document-pipeline
description: orchestrate the end-to-end document processing pipeline for the professional RAG application, from admin PDF upload through extraction, chunking, embedding, and ChromaDB persistence, with document lifecycle management and pipeline error handling.
---
# RAG Document Pipeline

## When to Use
- Implementing or modifying the admin PDF upload-to-index flow.
- Adding document deletion or replacement.
- Changing how documents move through extraction, chunking, and embedding stages.
- Debugging pipeline failures or partial processing states.

## Pipeline Stages

```
Upload -> Validate -> Extract -> Chunk -> Embed -> Store (ChromaDB)
```

Each stage has a dedicated skill; this skill defines how they connect and what happens when one fails.

## Procedure
1. Accept uploaded files through the `POST /documents` endpoint (admin-only, protected by `rag-authentication`).
2. **Validate** each file per `pdf-upload-validation`: check signature, size limits, deduplication. Reject the entire batch if any file fails.
3. **Save** validated PDFs to the configured `UPLOAD_DIR` with a SHA-256-based filename to prevent path traversal and collisions.
4. **Extract** page-aware text per `pdf-text-extraction`. Record extraction status per document.
5. **Chunk** extracted text per `document-chunking`. Use stable chunk IDs in `<sha256>:p<page>:c<ordinal>` format.
6. **Embed** chunks using the Bosch LLM Farm embedding endpoint per `bosch-llm-farm`. Batch embedding calls.
7. **Store** embeddings and chunk metadata in ChromaDB per `chromadb-vector-store`. Delete existing chunks for a document before re-adding.
8. **Record** document metadata (ID, display name, page count, upload timestamp, status) for the document list API.
9. Return a structured response with per-document status (success, scan-detected, or error with reason).

## Document Lifecycle

### Upload
- Admin uploads one or more PDFs in a single request.
- Each PDF is processed independently; one failure does not block others in the same batch.
- Duplicate detection uses SHA-256 of file content; identical files are reported but not re-processed.

### Deletion
- `DELETE /documents/{id}` removes the PDF file, its ChromaDB chunks (filtered by `document_id`), and its metadata record.
- Deletion is idempotent; deleting a nonexistent document returns success.

### Replacement
- Uploading a PDF with the same content hash as an existing document is a no-op.
- Uploading a PDF with new content under the same display name creates a new document; the old one remains unless explicitly deleted.

## Error Handling
- If extraction fails for a document, skip chunking and embedding for that document and record the error.
- If embedding fails mid-batch, record which chunks succeeded and report the failure. Do not leave partially embedded documents in a queryable state.
- If ChromaDB write fails, do not report the document as successfully indexed.
- Surface all errors through the API response with document-level granularity.

## Cross-Skill Integration
This skill orchestrates but does not duplicate the following skills:
- `pdf-upload-validation`: file-level validation rules and limits.
- `pdf-text-extraction`: page-aware text extraction procedure.
- `document-chunking`: chunking parameters and stable ID format.
- `bosch-llm-farm`: embedding client configuration.
- `chromadb-vector-store`: collection management and chunk storage.

Defer to each skill's rules and acceptance checks for its stage. This skill owns the connections between stages and the pipeline-level error handling.

## Rules
- Never store raw PDF bytes in ChromaDB; store only chunk text and metadata.
- Never use the uploaded filename as a filesystem path; derive storage paths from content hashes.
- Process documents atomically: a document is either fully indexed or not indexed at all.
- Delete all existing chunks for a document ID before re-indexing to avoid stale data.
- Keep the pipeline synchronous for the MVP; do not add background task queues unless explicitly requested.
- Log pipeline progress but never log document content or credentials.

## Acceptance Checks
- Uploading a valid PDF results in searchable chunks in ChromaDB with correct document name and page metadata.
- Uploading a corrupt or encrypted PDF returns a clear error without crashing the pipeline or affecting other documents.
- Deleting a document removes its file, chunks, and metadata completely.
- Re-uploading identical content is detected and skipped.
- A scan-only PDF is flagged with an appropriate status.
- Pipeline errors are reported per-document, not as a single batch failure.
- ChromaDB data persists across server restarts.
