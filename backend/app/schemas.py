"""Request and response shapes (Pydantic). This is the API contract for the frontend."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Status = Literal["open", "in_progress", "resolved", "closed"]


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5)
    category: Optional[str] = Field(default=None, max_length=100)


class TicketUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=200)
    description: Optional[str] = Field(default=None, min_length=5)
    category: Optional[str] = Field(default=None, max_length=100)
    status: Optional[Status] = None


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    category: Optional[str]
    status: Status
    created_at: datetime
    updated_at: datetime


class PredictRequest(BaseModel):
    text: str = Field(min_length=3)


class PredictResponse(BaseModel):
    category: str
    confidence: Optional[float] = None
