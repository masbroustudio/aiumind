from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


from app.models.chat_message import ChatMessage  # noqa: E402, F401
from app.models.chat_thread import ChatThread  # noqa: E402, F401
from app.models.edge import Edge  # noqa: E402, F401
from app.models.node import Node  # noqa: E402, F401
from app.models.node_chunk import NodeChunk  # noqa: E402, F401
from app.models.refresh_token import RefreshToken  # noqa: E402, F401
from app.models.usage_event import UsageEvent  # noqa: E402, F401
from app.models.user import User  # noqa: E402, F401
from app.models.user_settings import UserSettings  # noqa: E402, F401
