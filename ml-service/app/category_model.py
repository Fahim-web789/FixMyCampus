from sentence_transformers import SentenceTransformer, util
import torch

_model = None

CATEGORY_LIST = [
    {"main": "Electrical", "sub": "socket", "priority": "high"},
    {"main": "Electrical", "sub": "light", "priority": "medium"},
    {"main": "Network", "sub": "wifi", "priority": "medium"},
    {"main": "Plumbing", "sub": "water leak", "priority": "urgent"},
    {"main": "Furniture", "sub": "desk/chair damage", "priority": "low"},
    {"main": "Sanitation", "sub": "trash/cleaning", "priority": "low"},
    {"main": "Building", "sub": "wall/window damage", "priority": "medium"},
    {"main": "Classroom Equipment", "sub": "projector/mic", "priority": "medium"},
]


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def predict_category(text: str):
    model = _get_model()
    reference_texts = [f"{item['main']} {item['sub']}" for item in CATEGORY_LIST]

    query_emb = model.encode(text, convert_to_tensor=True)
    ref_emb = model.encode(reference_texts, convert_to_tensor=True)

    similarities = util.cos_sim(query_emb, ref_emb)[0]
    best_index = int(torch.argmax(similarities))
    best_match = CATEGORY_LIST[best_index]
    confidence = float(similarities[best_index])

    return {
        "main_category": best_match["main"],
        "sub_category": best_match["sub"],
        "suggested_priority": best_match["priority"],
        "confidence": round(confidence, 3)
    }
