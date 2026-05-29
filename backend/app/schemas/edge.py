import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EdgeCreate(BaseModel):
    source_id: uuid.UUID
    target_id: uuid.UUID
    relation: str = Field(default="related", min_length=1, max_length=100)
    meta: dict | None = None


class EdgeUpdate(BaseModel):
    relation: str | None = Field(default=None, min_length=1, max_length=100)
    meta: dict | None = None


class EdgeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    source_id: uuid.UUID
    target_id: uuid.UUID
    relation: str
    meta: dict | None = None
    created_at: datetime


class EdgeListResponse(BaseModel):
    items: list[EdgeResponse]
    total: int
    has_more: bool
