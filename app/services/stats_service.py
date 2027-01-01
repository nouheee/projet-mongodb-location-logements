from datetime import datetime, timezone
from bson import ObjectId
from fastapi import HTTPException
from app.database import db

listings_collection = db["listings"]
users_collection = db["users"]


def pipeline_classement(ville, avis_minimum, limite):
    return [
        {"$match": {"ville": ville, "statut": "actif", "nb_avis": {"$gte": avis_minimum}}},
        {"$sort": {"note_moyenne": -1, "nb_avis": -1}},
        {"$limit": limite},
        {"$project": {"titre": 1, "hote_nom": 1, "prix_par_nuit": 1, "note_moyenne": 1, "nb_avis": 1}}
    ]


def pipeline_revenus(hote_id, maintenant):
    return [
        {"$match": {"hote_id": hote_id}},
        {"$lookup": {
            "from": "bookings",
            "localField": "_id",
            "foreignField": "logement_id",
            "pipeline": [
                {"$match": {"statut": "confirmee"}},
                {"$group": {
                    "_id": None,
                    "nb_reservations": {"$sum": 1},
                    "revenu_encaisse": {"$sum": {
                        "$cond": [{"$lte": ["$date_depart", maintenant]}, "$prix_total", 0]}},
                    "revenu_a_venir": {"$sum": {
                        "$cond": [{"$gt": ["$date_depart", maintenant]}, "$prix_total", 0]}}
                }}
            ],
            "as": "stats"
        }},
        {"$unwind": {"path": "$stats", "preserveNullAndEmptyArrays": True}},
        {"$project": {
            "titre": 1,
            "ville": 1,
            "nb_reservations": {"$ifNull": ["$stats.nb_reservations", 0]},
            "revenu_encaisse": {"$ifNull": ["$stats.revenu_encaisse", 0]},
            "revenu_a_venir": {"$ifNull": ["$stats.revenu_a_venir", 0]}
        }},
        {"$sort": {"revenu_encaisse": -1}}
    ]


def f10_classement_ville(ville: str, avis_minimum: int, limite: int):
    logements = list(listings_collection.aggregate(
        pipeline_classement(ville, avis_minimum, limite)))

    for logement in logements:
        logement["_id"] = str(logement["_id"])

    return {"ville": ville, "avis_minimum": avis_minimum, "classement": logements}


def f10_revenus_hote(hote_id: str):
    if not ObjectId.is_valid(hote_id):
        raise HTTPException(status_code=422, detail="Identifiant d'hôte invalide.")

    hote = users_collection.find_one({"_id": ObjectId(hote_id)})
    if hote is None:
        raise HTTPException(status_code=404, detail="Hôte introuvable.")

    logements = list(listings_collection.aggregate(
        pipeline_revenus(hote["_id"], datetime.now(timezone.utc))))

    for logement in logements:
        logement["_id"] = str(logement["_id"])

    return {
        "hote_id": hote_id,
        "hote": hote["prenom"] + " " + hote["nom"],
        "nb_logements": len(logements),
        "nb_reservations": sum(l["nb_reservations"] for l in logements),
        "revenu_encaisse": sum(l["revenu_encaisse"] for l in logements),
        "revenu_a_venir": sum(l["revenu_a_venir"] for l in logements),
        "logements": logements
    }
