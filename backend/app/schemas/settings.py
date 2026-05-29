import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class UserSettingsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    preferred_provider: str
    preferred_model: str | None = None
    theme: str


class UserSettingsUpdate(BaseModel):
    preferred_provider: Literal["auto", "cerebras", "groq", "gemini"] | None = None
    preferred_model: str | None = None
    theme: Literal["dark", "light", "system"] | None = None


class RecentNode(BaseModel):
    id: uuid.UUID
    title: str
    node_type: str
    created_at: datetime


class DashboardStatsResponse(BaseModel):
    total_nodes: int
    total_edges: int
    avg_links: float
    most_common_type: str | None = None
    type_distribution: dict[str, int]
    recent_nodes: list[RecentNode]


class ExportNodeData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    content: str | None = None
    node_type: str
    tags: list[str] | None = None
    meta: dict | None = None
    created_at: datetime
    updated_at: datetime


class ExportEdgeData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    source_id: uuid.UUID
    target_id: uuid.UUID
    relation: str
    meta: dict | None = None
    created_at: datetime


class ExportThreadData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime


class ExportMessageData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    thread_id: uuid.UUID
    role: str
    content: str
    provider: str | None = None
    model: str | None = None
    created_at: datetime


class ExportDataResponse(BaseModel):
    user_id: uuid.UUID
    exported_at: datetime
    nodes: list[ExportNodeData]
    edges: list[ExportEdgeData]
    chat_threads: list[ExportThreadData]
    chat_messages: list[ExportMessageData]
