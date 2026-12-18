from bson import ObjectId
from app.database import db

# Accès aux collections MongoDB
bookings_collection = db["bookings"]
listings_collection = db["listings"]


def _convertir_reservation(reservation):
    """Transforme les ObjectId en texte pour pouvoir renvoyer du JSON."""
    reservation["_id"] = str(reservation["_id"])
    reservation["logement_id"] = str(reservation["logement_id"])
    reservation["voyageur_id"] = str(reservation["voyageur_id"])
    return reservation


# ---------------------------------------------------------------
# F5 - Lister les réservations d'un voyageur
# ---------------------------------------------------------------
def f5_lister_reservations_voyageur(voyageur_id: str, statut: str = None):

    # 1. Vérifier que l'identifiant est valide
    if not ObjectId.is_valid(voyageur_id):
        return None

    # 2. Filtre : les réservations de ce voyageur (+ statut si demandé)
    filtre = {"voyageur_id": ObjectId(voyageur_id)}
    if statut:
        filtre["statut"] = statut

    # 3. Une seule requête : le titre et la ville du logement sont déjà
    #    copiés dans la réservation (champ "logement", Extended Reference)
    reservations = list(
        bookings_collection.find(filtre).sort("date_arrivee", -1)
    )

    return {
        "voyageur_id": voyageur_id,
        "nombre_reservations": len(reservations),
        "reservations": [_convertir_reservation(r) for r in reservations]
    }


# ---------------------------------------------------------------
# F5 - Lister les réservations reçues par un hôte
# ---------------------------------------------------------------
def f5_lister_reservations_hote(hote_id: str, statut: str = None):

    if not ObjectId.is_valid(hote_id):
        return None

    # 1. Récupérer les identifiants des logements de cet hôte
    ids_logements = listings_collection.distinct(
        "_id", {"hote_id": ObjectId(hote_id)}
    )

    # 2. Récupérer les réservations de ces logements
    filtre = {"logement_id": {"$in": ids_logements}}
    if statut:
        filtre["statut"] = statut

    reservations = list(
        bookings_collection.find(filtre).sort("date_arrivee", -1)
    )

    return {
        "hote_id": hote_id,
        "nombre_logements": len(ids_logements),
        "nombre_reservations": len(reservations),
        "reservations": [_convertir_reservation(r) for r in reservations]
    }
