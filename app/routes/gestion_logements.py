"""Routes de l'API pour les logements : F6, F7, F9 (Shirel)."""
from typing import List, Optional

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

from app.services import gestion_logements_service as svc

router = APIRouter(prefix="/listings", tags=["listings"])


class LogementCreation(BaseModel):
    titre: str
    ville: str
    adresse: str
    description: str = ""
    capacite: int = Field(ge=1)
    prix_par_nuit: float = Field(gt=0)
    equipements: List[str] = []
    photos: List[str] = []
    hote_id: str


class LogementModification(BaseModel):
    hote_id: str
    titre: Optional[str] = None
    ville: Optional[str] = None
    adresse: Optional[str] = None
    description: Optional[str] = None
    capacite: Optional[int] = Field(default=None, ge=1)
    prix_par_nuit: Optional[float] = Field(default=None, gt=0)
    equipements: Optional[List[str]] = None
    photos: Optional[List[str]] = None
    statut: Optional[str] = None  # 'actif' | 'inactif' (disponibilite)


@router.post("", summary="F6 - Publier un logement", status_code=201)
def f6_publier(body: LogementCreation):
    return svc.f6_publier_logement(body.model_dump())


@router.patch("/{logement_id}", summary="F7 - Modifier tarifs, equipements, disponibilite")
def f7_modifier(logement_id: str, body: LogementModification):
    modifs = body.model_dump(exclude_unset=True, exclude={"hote_id"})
    return svc.f7_modifier_logement(logement_id, body.hote_id, modifs)


@router.delete("/{logement_id}", summary="F9 - Supprimer un logement")
def f9_supprimer(logement_id: str, hote_id: str = Query(...)):
    return svc.f9_supprimer_logement(logement_id, hote_id)
