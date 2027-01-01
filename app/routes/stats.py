from fastapi import APIRouter, Query
from app.services.stats_service import f10_classement_ville, f10_revenus_hote

router = APIRouter(prefix="/stats", tags=["Stats"])


@router.get("/classement", summary="F10 - Classement des logements d'une ville")
def f10_classement(ville: str, avis_minimum: int = Query(3, ge=1), limite: int = Query(10, ge=1, le=100)):
    return f10_classement_ville(ville, avis_minimum, limite)


@router.get("/hotes/{hote_id}/revenus", summary="F10 - Revenus d'un hôte")
def f10_revenus(hote_id: str):
    return f10_revenus_hote(hote_id)
