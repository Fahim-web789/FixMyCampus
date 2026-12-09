"""ML endpoint: /ml/predict-category

The backend does not hold the model. It forwards the text to the ML service
(Fahim's part) and returns the answer. Agreed contract with the ML service:

    POST {ML_SERVICE_URL}/predict
    request : {"text": "..."}
    response: {"category": "...", "confidence": 0.0-1.0}   (confidence optional)
"""
import httpx
from fastapi import APIRouter, HTTPException

from .. import schemas
from ..config import settings

router = APIRouter(prefix="/ml", tags=["ml"])


@router.post("/predict-category", response_model=schemas.PredictResponse)
async def predict_category(payload: schemas.PredictRequest):
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                f"{settings.ML_SERVICE_URL}/predict", json={"text": payload.text}
            )
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="ML service is not available")

    if "category" not in data:
        raise HTTPException(status_code=502, detail="ML service returned an unexpected answer")
    return schemas.PredictResponse(
        category=str(data["category"]), confidence=data.get("confidence")
    )
