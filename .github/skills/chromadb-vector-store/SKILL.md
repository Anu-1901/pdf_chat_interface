---
name: chromadb-vector-store
description: persist PDF embeddings in a local ChromaDB collection for durable multi-session retrieval. Use when replacing in-memory vector storage, configuring persistent ChromaDB, or managing collection lifecycle.
---
# ChromaDB Persistent Vector Store

## When to Use
- Replacing in-memory numpy vector indexes with persistent local storage.
- Building RAG applications that must retain embeddings across server restarts.
- Managing collection lifecycle (create, query, reset) for a shared PDF library.

## Architecture

Use ChromaDB in persistent client mode with a local directory. Each document set maps to a single collection. Chunks are stored with metadata preserving document ID, document name, page number, and chunk ID.

## Procedure
1. Initialize a `chromadb.PersistentClient` with a configured `path` from environment variables (default: `data/chromadb`).
2. Use a single collection named `pdf_library` for all shared library documents.
3. When adding documents, use the chunk ID as the ChromaDB document ID to enable deduplication.
4. Store metadata fields: `document_id`, `document_name`, `page_number`, `chunk_id`.
5. Use the embedding function from the Bosch LLM Farm skill; pass embeddings directly rather than relying on ChromaDB's built-in embedding functions.
6. For retrieval, query the collection with `n_results=k` and return chunks with distances converted to similarity scores.
7. When documents are removed or replaced, delete their chunks by metadata filter on `document_id`.

## Configuration
```dotenv
CHROMA_PERSIST_DIR="data/chromadb"
```

## Rules
- Always use `PersistentClient`, never `EphemeralClient`, for the shared library.
- Store the ChromaDB directory path in `.env`; never hard-code it.
- Add `data/chromadb/` to `.gitignore`.
- Chunk IDs must match the `document-chunking` skill's stable ID format: `<sha256>:p<page>:c<ordinal>`.
- Delete all chunks for a document ID before re-adding to avoid stale data.
- Never store raw PDF bytes in ChromaDB; store only chunk text and metadata.
- Keep the ChromaDB persist directory out of source control.

## Acceptance Checks
- ChromaDB persists data across server restarts.
- Querying returns chunks with correct document name, page number, and similarity score.
- Removing a document deletes only that document's chunks.
- Duplicate chunk IDs are handled via upsert without creating duplicates.
- The collection is queryable immediately after adding documents without manual persistence calls.
