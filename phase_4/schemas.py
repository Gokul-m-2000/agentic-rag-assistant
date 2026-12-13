from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal


class Question(BaseModel):
    question:str=Field(
        min_length=1,
        max_length=500
        )


class Answer(BaseModel):
    answer:str


class RebuildIndexResponse(BaseModel):
    status:str
    message:str


class HealthResponse(BaseModel):
    status:str
    database:str

class DocumentUploadResponse(BaseModel):
    document_id: int
    filename: str
    status: str
    chunk_count: int


class DocumentListItem(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    status: str

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    documents: list[DocumentListItem]
    total: int
    skip: int
    limit: int

class DocumentDeleteResponse(BaseModel):
    status: str
    message: str


class ConversationCreate(BaseModel):
    title: str = Field(
        default="New conversation",
        min_length=1,
        max_length=255,
    )


class ConversationResponse(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}


class ConversationListResponse(BaseModel):
    conversations: list[ConversationResponse]
    total: int
    skip: int
    limit: int


class MessageCreate(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str = Field(min_length=1)


class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    role: Literal["user", "assistant", "system"]
    content: str
    created_at: datetime
    model_config = {"from_attributes": True}


class MessageListResponse(BaseModel):
    messages: list[MessageResponse]
    total: int
    skip: int
    limit: int
