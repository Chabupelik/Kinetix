from __future__ import annotations

from fastapi import APIRouter

from app.schemas.common import ResponseOK
from app.schemas.presets import PresetsBundle
from app.services.preset_service import get_presets

router = APIRouter(prefix="/presets", tags=["Presets"])


@router.get(
    "",
    response_model=ResponseOK[PresetsBundle],
    summary="Получить встроенные варианты задач из методички",
)
async def list_presets() -> ResponseOK[PresetsBundle]:
    """Return built-in textbook variants across all 4 solver methods."""
    return ResponseOK(data=get_presets())
