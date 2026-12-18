from fastapi import APIRouter, HTTPException
from app.services.booking_service import (
    f5_lister_reservations_voyageur,
    f5_lister_reservations_hote
)

router = APIRouter(prefix="/bookings", tags=["Bookings"])


# F5 - Réservations d'un voyageur
@router.get("/voyageur/{voyageur_id}", summary="F5 - Réservations d'un voyageur")
def f5_reservations_voyageur(voyageur_id: str, statut: str = None):
    resultat = f5_lister_reservations_voyageur(voyageur_id, statut)
    if resultat is None:
        raise HTTPException(status_code=400, detail="Identifiant de voyageur invalide.")
    return resultat


# F5 - Réservations reçues par un hôte
@router.get("/hote/{hote_id}", summary="F5 - Réservations reçues par un hôte")
def f5_reservations_hote(hote_id: str, statut: str = None):
    resultat = f5_lister_reservations_hote(hote_id, statut)
    if resultat is None:
        raise HTTPException(status_code=400, detail="Identifiant d'hôte invalide.")
    return resultat
