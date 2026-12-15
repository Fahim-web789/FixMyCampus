import httpx
from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import Ticket
from ..schemas import TicketCreate, TicketOut, TicketSearchResponse

router = APIRouter(prefix="/tickets", tags=["tickets"])


def _ml_timeout(seconds: float) -> httpx.Timeout:
    return httpx.Timeout(seconds, connect=5.0)


def _ticket_text(title: str, description: str) -> str:
    return f"{title} {description}".strip()


# --------------------------------------------------------------------------- #
# create
# --------------------------------------------------------------------------- #
@router.post("/", response_model=TicketOut)
async def create_ticket(ticket: TicketCreate, db: Session = Depends(get_db)):
    main_cat, sub_cat, pred_priority, summary_text = "Uncategorized", "-", "medium", ""

    # Step 1: AI categorisation / priority / summary
    try:
        async with httpx.AsyncClient(timeout=_ml_timeout(90.0)) as client:
            ml_res = await client.post(
                f"{settings.ML_SERVICE_URL}/predict-category",
                json={"text": _ticket_text(ticket.title, ticket.description)},
            )
            ml_res.raise_for_status()
            ml_data = ml_res.json()
            main_cat = ml_data.get("main_category") or "Uncategorized"
            sub_cat = ml_data.get("sub_category") or "-"
            pred_priority = ml_data.get("suggested_priority") or "medium"
            summary_text = ml_data.get("summary") or ""
    except Exception as e:  # noqa: BLE001
        print("[ml] predict-category failed:", repr(e), flush=True)

    # Step 2: persist
    new_ticket = Ticket(
        title=ticket.title.strip(),
        description=ticket.description.strip(),
        campus=ticket.campus,
        area_type=ticket.area_type,
        apartment=ticket.apartment,
        building_no=ticket.building_no,
        room=ticket.room,
        main_category=main_cat,
        sub_category=sub_cat,
        priority=pred_priority,
        summary=summary_text,
    )
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    # Step 3: index for semantic search / duplicate detection
    try:
        async with httpx.AsyncClient(timeout=_ml_timeout(30.0)) as client:
            await client.post(
                f"{settings.ML_SERVICE_URL}/add-to-index",
                json={
                    "text": _ticket_text(ticket.title, ticket.description),
                    "campus": ticket.campus,
                    "apartment": ticket.apartment,
                    "building_no": ticket.building_no,
                    "ticket_id": new_ticket.id,
                },
            )
    except Exception as e:  # noqa: BLE001
        print("[ml] add-to-index failed:", repr(e), flush=True)

    return new_ticket


# --------------------------------------------------------------------------- #
# list / search
# --------------------------------------------------------------------------- #
@router.get("/", response_model=list[TicketOut])
async def get_all_tickets(
    db: Session = Depends(get_db),
    limit: int = Query(default=200, ge=1, le=1000),
):
    return (
        db.query(Ticket)
        .order_by(Ticket.created_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/search", response_model=TicketSearchResponse)
async def search_tickets(
    q: str = Query(..., min_length=1),
    mode: str = Query(default="semantic", pattern="^(semantic|keyword)$"),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """`mode=semantic` asks the ML service for embedding based matches.
    `mode=keyword` does a plain ILIKE search in Postgres."""
    query = q.strip()
    if not query:
        return TicketSearchResponse(mode=mode, count=0, items=[])

    if mode == "keyword":
        return _keyword_search(db, query, limit)

    try:
        async with httpx.AsyncClient(timeout=_ml_timeout(60.0)) as client:
            ml_res = await client.post(
                f"{settings.ML_SERVICE_URL}/find-similar",
                json={"query": query, "top_k": limit},
            )
            ml_res.raise_for_status()
            results = ml_res.json().get("results", [])
    except Exception as e:  # noqa: BLE001
        print("[ml] find-similar failed, using keyword search:", repr(e), flush=True)
        return _keyword_search(db, query, limit)

    if not results:
        # Nothing semantically close (or the index is still warming up).
        # The keyword fallback keeps the UI useful instead of showing 0 rows.
        return _keyword_search(db, query, limit)

    ids = [item["ticket_id"] for item in results]
    scores = {item["ticket_id"]: item["similarity"] for item in results}

    tickets = db.query(Ticket).filter(Ticket.id.in_(ids)).all()
    by_id = {t.id: t for t in tickets}

    ordered = []
    for ticket_id in ids:  # keep similarity order
        ticket = by_id.get(ticket_id)
        if ticket is None:  # deleted from the DB but still in the index
            continue
        ticket.similarity = scores.get(ticket_id)
        ordered.append(ticket)

    return TicketSearchResponse(mode="semantic", count=len(ordered), items=ordered)


def _keyword_search(db: Session, query: str, limit: int) -> TicketSearchResponse:
    like = f"%{query}%"
    rows = (
        db.query(Ticket)
        .filter(
            or_(
                Ticket.title.ilike(like),
                Ticket.description.ilike(like),
                Ticket.summary.ilike(like),
                Ticket.main_category.ilike(like),
                Ticket.sub_category.ilike(like),
                Ticket.room.ilike(like),
            )
        )
        .order_by(Ticket.created_at.desc())
        .limit(limit)
        .all()
    )
    return TicketSearchResponse(mode="keyword", count=len(rows), items=rows)


# --------------------------------------------------------------------------- #
# duplicate check (used before submitting a report)
# --------------------------------------------------------------------------- #
@router.get("/search-duplicates")
async def search_duplicates(
    text: str = Query(..., min_length=3),
    campus: str | None = Query(default=None),
    apartment: str | None = Query(default=None),
    building_no: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    try:
        async with httpx.AsyncClient(timeout=_ml_timeout(30.0)) as client:
            res = await client.post(
                f"{settings.ML_SERVICE_URL}/find-duplicates",
                json={
                    "text": text,
                    "campus": campus,
                    "apartment": apartment,
                    "building_no": building_no,
                },
            )
            res.raise_for_status()
            # The ML service returns {"duplicates": [...]}. The previous code
            # iterated over the dict itself, which raised a TypeError and was
            # silently swallowed into an empty result.
            duplicate_list = res.json().get("duplicates", [])
    except Exception as e:  # noqa: BLE001
        print("[ml] find-duplicates failed, fallback empty:", repr(e), flush=True)
        return {"duplicates": [], "count": 0}

    if not duplicate_list:
        return {"duplicates": [], "count": 0}

    scores = {item["ticket_id"]: item["similarity"] for item in duplicate_list}
    tickets = db.query(Ticket).filter(Ticket.id.in_(list(scores.keys()))).all()

    duplicates = []
    for ticket in tickets:
        ticket.similarity = scores.get(ticket.id)
        duplicates.append(TicketOut.model_validate(ticket).model_dump())

    duplicates.sort(key=lambda item: item["similarity"] or 0, reverse=True)
    return {"duplicates": duplicates, "count": len(duplicates)}
