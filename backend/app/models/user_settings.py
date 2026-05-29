import uuid
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class UserSettings(Base):
    __tablename__ = "user_settings"

    user_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid,
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    preferred_provider: Mapped[str] = mapped_column(
        sa.String, default="auto", server_default="auto"
    )
    preferred_model: Mapped[str | None] = mapped_column(sa.String, nullable=True)
    theme: Mapped[str] = mapped_column(sa.String, default="dark", server_default="dark")
    byok_encrypted: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )
