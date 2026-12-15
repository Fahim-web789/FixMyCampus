from datetime import datetime

from pydantic import BaseModel

from .models import TicketStatus


class TicketCreate(BaseModel):
    title: str
    description: str
    campus: str
    area_type: str = "dormitory"
    apartment: str | None = None
    building_no: int | None = None
    room: str


class TicketOut(BaseModel):
    id: int
    title: str
    description: str
    campus: str | None
    area_type: str | None
    apartment: str | None
    building_no: int | None
    room: str | None
    main_category: str
    sub_category: str
    priority: str
    summary: str
    status: TicketStatus
    created_at: datetime
    similarity: float | None = None

    class Config:
        from_attributes = True


class TicketSearchResponse(BaseModel):
    mode: str          # "semantic" | "keyword"
    count: int
    items: list[TicketOut]
