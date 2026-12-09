from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=5000)
    conversation_history: list[ChatMessage] = Field(default_factory=list)


class SourceResponse(BaseModel):
    document_name: str
    document_id: str
    page_number: int
    quote: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]
    grounded: bool
