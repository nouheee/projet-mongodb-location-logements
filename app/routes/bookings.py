from datetime import datetime
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.booking_service import (
    ErreurReservation,
    f3_reserver_logement,
    f4_annuler_reservation,
    f5_lister_reservations_voyageur,
    f5_lister_reservations_hote
)

router = APIRouter(prefix="/bookings", tags=["Bookings"])


class DemandeReservation(BaseModel):
    logement_id: str
    voyageur_id: str
    date_arrivee: datetime
    date_depart: datetime
    nombre_voyageurs: int


# F3 - Réserver un logement
@router.post("", status_code=201, summary="F3 - Réserver un logement")
def f3_reserver(demande: DemandeReservation):
    try:
        return f3_reserver_logement(
            demande.logement_id,
            demande.voyageur_id,
            demande.date_arrivee,
            demande.date_depart,
            demande.nombre_voyageurs
        )
    except ErreurReservation as e:
        raise HTTPException(status_code=e.code, detail=e.message)


# F4 - Annuler une réservation
@router.patch("/{reservation_id}/annulation", summary="F4 - Annuler une réservation")
def f4_annuler(reservation_id: str):
    try:
        return f4_annuler_reservation(reservation_id)
    except ErreurReservation as e:
        raise HTTPException(status_code=e.code, detail=e.message)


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
