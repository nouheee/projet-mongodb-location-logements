from datetime import datetime, timezone
from bson import ObjectId
from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError
from app.database import db, client

reviews_collection = db["reviews"]
listings_collection = db["listings"]
bookings_collection = db["bookings"]
users_collection = db["users"]


def f8_deposer_avis(reservation_id: str, voyageur_id: str, note: int, commentaire: str):

    if not ObjectId.is_valid(reservation_id) or not ObjectId.is_valid(voyageur_id):
        raise HTTPException(status_code=422, detail="Identifiant invalide.")

    maintenant = datetime.now(timezone.utc).replace(tzinfo=None)

    def operations(session):
        reservation = bookings_collection.find_one(
            {"_id": ObjectId(reservation_id)}, session=session)
        if reservation is None:
            raise HTTPException(status_code=404, detail="Réservation introuvable.")
        if reservation["voyageur_id"] != ObjectId(voyageur_id):
            raise HTTPException(status_code=403, detail="Cette réservation est à un autre voyageur.")
        if reservation["statut"] != "confirmee":
            raise HTTPException(status_code=409, detail="La réservation est annulée.")
        if reservation["date_depart"] > maintenant:
            raise HTTPException(status_code=409, detail="Le séjour n'est pas terminé.")

        avis_existant = reviews_collection.find_one(
            {"reservation_id": reservation["_id"]}, session=session)
        if avis_existant:
            raise HTTPException(status_code=409, detail="Un avis existe déjà pour cette réservation.")

        logement = listings_collection.find_one(
            {"_id": reservation["logement_id"]}, session=session)
        voyageur = users_collection.find_one(
            {"_id": reservation["voyageur_id"]}, session=session)
        if logement is None or voyageur is None:
            raise HTTPException(status_code=404, detail="Logement ou voyageur introuvable.")

        avis = {
            "logement_id": logement["_id"],
            "reservation_id": reservation["_id"],
            "voyageur_id": voyageur["_id"],
            "note": note,
            "commentaire": commentaire,
            "date_avis": maintenant
        }
        resultat = reviews_collection.insert_one(avis, session=session)

        nb_avis = logement["nb_avis"]
        ancienne_note = logement["note_moyenne"] or 0
        nouvelle_note = round((ancienne_note * nb_avis + note) / (nb_avis + 1), 2)

        resume_avis = {
            "avis_id": resultat.inserted_id,
            "auteur": voyageur["prenom"],
            "note": note,
            "commentaire": commentaire,
            "date_avis": maintenant
        }
        listings_collection.update_one(
            {"_id": logement["_id"]},
            {
                "$set": {"note_moyenne": nouvelle_note, "nb_avis": nb_avis + 1},
                "$push": {"derniers_avis": {
                    "$each": [resume_avis],
                    "$sort": {"date_avis": -1},
                    "$slice": 5
                }}
            },
            session=session)

        return {
            "avis_id": str(resultat.inserted_id),
            "logement_id": str(logement["_id"]),
            "note_moyenne": nouvelle_note,
            "nb_avis": nb_avis + 1
        }

    try:
        with client.start_session() as session:
            return session.with_transaction(operations)
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Un avis existe déjà pour cette réservation.")
