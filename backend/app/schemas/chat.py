import uuid
from datetime import datetime

from pydantic import BaseModel


class ThreadCreate(BaseModel):
    title: str | None = None


class ThreadResponse(BaseModel):
    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime


class ThreadListResponse(BaseModel):
    threads: list[ThreadResponse]


class MessageResponse(BaseModel):
    id: uuid.UUID
    thread_id: uuid.UUID
    role: str
    content: str
    provider: str | None = None
    model: str | None = None
    cited_node_ids: list[uuid.UUID] = []
    tokens_in: int | None = None
    tokens_out: int | None = None
    created_at: datetime


class ThreadDetailResponse(BaseModel):
    thread: ThreadResponse
    messages: list[MessageResponse]


class ChatStreamRequest(BaseModel):
    thread_id: uuid.UUID | None = None
    question: str
    preferred_provider: str | None = None
