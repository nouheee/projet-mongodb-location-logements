from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.services.review_service import f8_deposer_avis

router = APIRouter(prefix="/reviews", tags=["Reviews"])


class DemandeAvis(BaseModel):
    reservation_id: str
    voyageur_id: str
    note: int = Field(ge=1, le=5)
    commentaire: str = ""


@router.post("", status_code=201, summary="F8 - Déposer un avis")
def f8_deposer(demande: DemandeAvis):
    return f8_deposer_avis(
        demande.reservation_id,
        demande.voyageur_id,
        demande.note,
        demande.commentaire
    )
