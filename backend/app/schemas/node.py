import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ALLOWED_NODE_TYPES = Literal[
    "note", "idea", "research", "meeting", "code", "article", "book", "person"
]


class NodeCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    content: str | None = None
    node_type: ALLOWED_NODE_TYPES = "note"
    tags: list[str] | None = None
    meta: dict | None = None


class NodeUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=500)
    content: str | None = None
    node_type: ALLOWED_NODE_TYPES | None = None
    tags: list[str] | None = None
    meta: dict | None = None


class NodeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    content: str | None = None
    node_type: str
    tags: list[str] | None = None
    meta: dict | None = None
    created_at: datetime
    updated_at: datetime


class NodeListResponse(BaseModel):
    items: list[NodeResponse]
    total: int
    has_more: bool
