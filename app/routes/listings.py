
from fastapi import APIRouter, Query
from datetime import datetime
from app.services.listing_service import rechercher_logements
from bson import ObjectId
from fastapi.encoders import jsonable_encoder

router = APIRouter(prefix="/listings", tags=["Listings"])


@router.get("/recherche")
def rechercher(
    ville: str,
    date_arrivee: datetime,
    date_depart: datetime,
    nombre_voyageurs: int,
    prix_maximum: float = None,
    equipements: list[str] = Query(default=None),
    page: int = 1,
    limite: int = 10
):
    if date_depart <= date_arrivee:
        return {"erreur": "La date de départ doit être après la date d'arrivée."}

    if page < 1 or limite < 1:
        return {"erreur": "La page et la limite doivent être positives."}

    resultat = rechercher_logements(
        ville,
        date_arrivee,
        date_depart,
        nombre_voyageurs,
        prix_maximum,
        equipements,
        page,
        limite
    )

    for logement in resultat["logements"]:
        logement["_id"] = str(logement["_id"])
        logement["hote_id"] = str(logement["hote_id"])

    return resultat
