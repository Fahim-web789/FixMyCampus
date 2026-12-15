from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
from sqlalchemy.sql import func
from .database import Base
import enum

class TicketStatus(str, enum.Enum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    description = Column(Text, nullable=False)
    campus = Column(String, nullable=False)
    area_type = Column(String, nullable=False)
    apartment = Column(String, nullable=True)
    building_no = Column(Integer, nullable=True)
    room = Column(String, nullable=False)

    main_category = Column(String, default="Uncategorized")
    sub_category = Column(String, default="-")
    priority = Column(String, default="medium")
    summary = Column(Text, default="")

    status = Column(Enum(TicketStatus), default=TicketStatus.open)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
