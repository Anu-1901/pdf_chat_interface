from fastapi import APIRouter, HTTPException, status

from backend.app.schemas.chat import ChatRequest, ChatResponse, SourceResponse
from backend.app.services.rag import answer_question
from backend.app.services.vector_store import get_document_count

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if get_document_count() == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No documents in the library. An administrator must upload PDFs first.",
        )

    try:
        history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.conversation_history
        ]
        result = answer_question(
            question=request.question,
            conversation_history=history,
        )
        return ChatResponse(
            answer=result["answer"],
            sources=[SourceResponse(**s) for s in result["sources"]],
            grounded=result["grounded"],
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The chat service is temporarily unavailable. Please try again.",
        )
