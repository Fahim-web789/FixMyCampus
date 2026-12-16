from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Ticket, TicketStatus, User
from ..schemas import StatsOut
from ..security import require_admin, require_staff

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=StatsOut)
def stats(db: Session = Depends(get_db), _: User = Depends(require_staff)):
    total = db.query(func.count(Ticket.id)).scalar() or 0

    def count_status(value: str) -> int:
        return (
            db.query(func.count(Ticket.id)).filter(Ticket.status == value).scalar() or 0
        )

    urgent = (
        db.query(func.count(Ticket.id)).filter(Ticket.priority == "urgent").scalar() or 0
    )
    users = db.query(func.count(User.id)).scalar() or 0

    by_category = {
        row[0] or "Uncategorized": row[1]
        for row in db.query(Ticket.main_category, func.count(Ticket.id))
        .group_by(Ticket.main_category)
        .all()
    }
    by_priority = {
        row[0] or "medium": row[1]
        for row in db.query(Ticket.priority, func.count(Ticket.id))
        .group_by(Ticket.priority)
        .all()
    }

    resolved_rows = (
        db.query(Ticket.created_at, Ticket.resolved_at)
        .filter(Ticket.resolved_at.isnot(None))
        .all()
    )
    durations = [
        (resolved - created).total_seconds() / 3600
        for created, resolved in resolved_rows
        if created and resolved
    ]
    avg_hours = round(sum(durations) / len(durations), 1) if durations else None

    return StatsOut(
        total=total,
        open=count_status(TicketStatus.open.value),
        in_progress=count_status(TicketStatus.in_progress.value),
        resolved=count_status(TicketStatus.resolved.value),
        urgent=urgent,
        users=users,
        by_category=by_category,
        by_priority=by_priority,
        avg_resolution_hours=avg_hours,
    )


@router.get("/users")
def list_users(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    rows = (
        db.query(User, func.count(Ticket.id))
        .outerjoin(Ticket, Ticket.user_id == User.id)
        .group_by(User.id)
        .order_by(User.created_at.desc())
        .all()
    )
    return [
        {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role,
            "reports": count,
            "created_at": user.created_at,
        }
        for user, count in rows
    ]
