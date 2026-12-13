
from fastapi import APIRouter, HTTPException
from bson import ObjectId
from app.services.listing_detail_service import obtenir_details_logement

router = APIRouter(prefix="/listings", tags=["Listings"])


@router.get("/{logement_id}")
def consulter_details(logement_id: str):

    resultat = obtenir_details_logement(logement_id)

    if resultat is None:
        raise HTTPException(
            status_code=404,
            detail="Logement introuvable ou identifiant invalide."
        )

    # Convertir les ObjectId en chaînes pour JSON
    logement = resultat["logement"]
    logement["_id"] = str(logement["_id"])
    logement["hote_id"] = str(logement["hote_id"])

    resultat["logement"] = logement

    return resultat
