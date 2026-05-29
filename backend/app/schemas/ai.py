import uuid

from pydantic import BaseModel, model_validator


class SummarizeRequest(BaseModel):
    text: str | None = None
    node_id: uuid.UUID | None = None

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
