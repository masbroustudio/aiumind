import uuid

from pydantic import BaseModel, field_validator, model_validator


class SummarizeRequest(BaseModel):
    text: str | None = None
    node_id: uuid.UUID | None = None

    @field_validator("text")
    @classmethod
    def text_max_length(cls, v: str | None) -> str | None:
        if v is not None and len(v) > 50000:
            raise ValueError("text must be at most 50000 characters")
        return v

    @model_validator(mode="after")
    def check_one_provided(self):
        if not self.text and not self.node_id:
            raise ValueError("Either 'text' or 'node_id' must be provided")
        return self


class TagsRequest(BaseModel):
    title: str
    content: str


class TagsResponse(BaseModel):
    tags: list[str]


class ProviderStatus(BaseModel):
    name: str
    healthy: bool
    model: str


class ProvidersResponse(BaseModel):
    providers: list[ProviderStatus]
