from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from .category_model import predict_category
from .duplicate_matcher import (
    add_ticket_to_index,
    find_duplicates,
    search_similar_tickets,
    get_indexed_ids
)

app = FastAPI(title="FixMyCampus ML Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CategoryRequest(BaseModel):
    text: str


class AddIndexRequest(BaseModel):
    text: str
    campus: str
    apartment: str | None
    building_no: int | None
    ticket_id: int


class DuplicateRequest(BaseModel):
    text: str
    campus: str
    apartment: str | None
    building_no: int | None


class SimilarRequest(BaseModel):
    query: str


@app.get("/health")
def health():
    return {"status": "healthy", "service": "ml-service"}


@app.get("/debug-index")
def debug_index():
    return {"indexed_ticket_ids": get_indexed_ids()}


@app.post("/predict-category")
def predict_category_endpoint(req: CategoryRequest):
    result = predict_category(req.text)
    return result


@app.post("/add-to-index")
def add_index_endpoint(req: AddIndexRequest):
    add_ticket_to_index(
        text=req.text,
        campus=req.campus,
        apartment=req.apartment,
        building_no=req.building_no,
        ticket_id=req.ticket_id
    )
    return {"ok": True}


@app.post("/find-duplicates")
def duplicates_endpoint(req: DuplicateRequest):
    return {"duplicates": find_duplicates(
        text=req.text,
        campus=req.campus,
        apartment=req.apartment,
        building_no=req.building_no
    )}


@app.post("/find-similar")
def find_similar_endpoint(req: SimilarRequest):
    similar_ids = search_similar_tickets(req.query, threshold=0.35)
    return {"similar_ticket_ids": similar_ids}
