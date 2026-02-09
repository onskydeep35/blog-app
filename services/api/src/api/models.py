from pydantic import BaseModel
from typing import Optional, Literal

class PostResponse(BaseModel):
    id: str
    title: str
    content: str
    author: str
    created_at: str


class CreatePostRequest(BaseModel):
    title: str
    content: str
    author: str


class GrpcHealthResponse(BaseModel):
    grpc_up: bool
    service: str = ""
    status: Literal["SERVING","NOT_SERVING","UNAVAILABLE"] = None
    details: Optional[str] = None     # error/details when grpc_up=False