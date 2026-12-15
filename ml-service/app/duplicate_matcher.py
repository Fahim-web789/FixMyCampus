from sentence_transformers import SentenceTransformer, util
import torch

print("Loading embedding model on startup...")
_model = SentenceTransformer("all-MiniLM-L6-v2")
print("Model loaded successfully.")

_index = dict()


def add_ticket_to_index(text: str, campus, apartment, building_no, ticket_id: int):
    try:
        emb = _model.encode(text, convert_to_tensor=True)
        _index[ticket_id] = {
            "emb": emb,
            "campus": campus,
            "apartment": apartment,
            "building_no": building_no
        }
    except Exception as err:
        print("Index error:", err)


def search_similar_tickets(query_text: str, threshold: float = 0.35):
    try:
        query_emb = _model.encode(query_text, convert_to_tensor=True)
        matches = []
        for ticket_id, entry in _index.items():
            sim = float(util.cos_sim(query_emb, entry["emb"])[0][0])
            if sim >= threshold:
                matches.append(ticket_id)
        return matches
    except Exception as err:
        print("Search error:", err)
        return []


def find_duplicates(text: str, campus, apartment, building_no):
    try:
        target_emb = _model.encode(text, convert_to_tensor=True)
        duplicates = []
        for ticket_id, entry in _index.items():
            if entry["campus"] != campus:
                continue

            sim = float(util.cos_sim(target_emb, entry["emb"])[0][0])
            if sim >= 0.55:
                duplicates.append({
                    "ticket_id": ticket_id,
                    "similarity": sim,
                    "campus": entry["campus"],
                    "apartment": entry["apartment"],
                    "building_no": entry["building_no"]
                })
        duplicates.sort(key=lambda x: x["similarity"], reverse=True)
        return duplicates
    except Exception as err:
        print("Duplicate search error:", err)
        return []


def get_indexed_ids():
    return list(_index.keys())
