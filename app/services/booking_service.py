from bson import ObjectId
from app.database import db, client

bookings_collection = db["bookings"]
listings_collection = db["listings"]
users_collection = db["users"]


class ErreurReservation(Exception):
    """Erreur renvoyée à l'API avec un code HTTP (400, 404, 409)."""
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message


def _convertir_reservation(reservation):
    """Transforme les ObjectId en texte pour pouvoir renvoyer du JSON."""
    reservation["_id"] = str(reservation["_id"])
    reservation["logement_id"] = str(reservation["logement_id"])
    reservation["voyageur_id"] = str(reservation["voyageur_id"])
    return reservation


# F3 - Réserver un logement

def f3_reserver_logement(logement_id: str, voyageur_id: str,
                         date_arrivee, date_depart, nombre_voyageurs: int):

    # 1. Vérifications simples
    if not ObjectId.is_valid(logement_id) or not ObjectId.is_valid(voyageur_id):
        raise ErreurReservation(400, "Identifiant invalide.")
    if date_depart <= date_arrivee:
        raise ErreurReservation(400, "La date de départ doit être après la date d'arrivée.")
    if nombre_voyageurs < 1:
        raise ErreurReservation(400, "Le nombre de voyageurs doit être positif.")

    def operations(session):
        # 2. Le logement et le voyageur existent
        logement = listings_collection.find_one(
            {"_id": ObjectId(logement_id), "statut": "actif"}, session=session)
        if logement is None:
            raise ErreurReservation(404, "Logement introuvable ou inactif.")
        if users_collection.find_one({"_id": ObjectId(voyageur_id)}, session=session) is None:
            raise ErreurReservation(404, "Voyageur introuvable.")
        if logement["capacite"] < nombre_voyageurs:
            raise ErreurReservation(400, "Capacité du logement insuffisante.")

        # 3. Aucune réservation confirmée ne chevauche ces dates
        conflit = bookings_collection.find_one({
            "logement_id": logement["_id"],
            "statut": "confirmee",
            "date_arrivee": {"$lt": date_depart},
            "date_depart": {"$gt": date_arrivee}
        }, session=session)
        if conflit:
            raise ErreurReservation(409, "Le logement est déjà réservé sur ces dates.")

        # 4. Écriture sur le logement : deux réservations simultanées
        #    entrent en conflit, une seule passe
        listings_collection.update_one(
            {"_id": logement["_id"]},
            {"$inc": {"nb_reservations": 1}},
            session=session)

        # 5. Création de la réservation (copie titre + ville : Extended Reference)
        nuits = (date_depart - date_arrivee).days
        reservation = {
            "logement_id": logement["_id"],
            "voyageur_id": ObjectId(voyageur_id),
            "logement": {"titre": logement["titre"], "ville": logement["ville"]},
            "date_arrivee": date_arrivee,
            "date_depart": date_depart,
            "nombre_voyageurs": nombre_voyageurs,
            "prix_total": nuits * logement["prix_par_nuit"],
            "statut": "confirmee"
        }
        bookings_collection.insert_one(reservation, session=session)
        return reservation

    # Transaction : tout est écrit, ou rien
    with client.start_session() as session:
        reservation = session.with_transaction(operations)

    return _convertir_reservation(reservation)


# F4 - Annuler une réservation

def f4_annuler_reservation(reservation_id: str):

    # 1. Vérifier l'identifiant
    if not ObjectId.is_valid(reservation_id):
        raise ErreurReservation(400, "Identifiant invalide.")

    def operations(session):
        # 2. La réservation existe et n'est pas déjà annulée
        reservation = bookings_collection.find_one(
            {"_id": ObjectId(reservation_id)}, session=session)
        if reservation is None:
            raise ErreurReservation(404, "Réservation introuvable.")
        if reservation["statut"] != "confirmee":
            raise ErreurReservation(409, "Cette réservation ne peut pas être annulée.")

        # 3. Changer le statut : les dates redeviennent libres pour F1 et F3
        bookings_collection.update_one(
            {"_id": reservation["_id"]},
            {"$set": {"statut": "annulee"}},
            session=session)

        # 4. Mettre à jour le compteur du logement
        listings_collection.update_one(
            {"_id": reservation["logement_id"]},
            {"$inc": {"nb_reservations": -1}},
            session=session)

        reservation["statut"] = "annulee"
        return reservation

    # Transaction : la réservation et le logement restent cohérents
    with client.start_session() as session:
        reservation = session.with_transaction(operations)

    return _convertir_reservation(reservation)


# F5 - Lister les réservations d'un voyageur

def f5_lister_reservations_voyageur(voyageur_id: str, statut: str = None):

    # 1. Vérifier l'identifiant
    if not ObjectId.is_valid(voyageur_id):
        return None

    # 2. Filtre : réservations du voyageur (+ statut si demandé)
    filtre = {"voyageur_id": ObjectId(voyageur_id)}
    if statut:
        filtre["statut"] = statut

    # 3. Une seule requête : titre et ville déjà copiés dans la réservation
    reservations = list(
        bookings_collection.find(filtre).sort("date_arrivee", -1)
    )

    return {
        "voyageur_id": voyageur_id,
        "nombre_reservations": len(reservations),
        "reservations": [_convertir_reservation(r) for r in reservations]
    }


# F5 - Lister les réservations reçues par un hôte

def f5_lister_reservations_hote(hote_id: str, statut: str = None):

    # 1. Vérifier l'identifiant
    if not ObjectId.is_valid(hote_id):
        return None

    # 2. Logements de cet hôte
    ids_logements = listings_collection.distinct(
        "_id", {"hote_id": ObjectId(hote_id)}
    )

    # 3. Réservations de ces logements (+ statut si demandé)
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
