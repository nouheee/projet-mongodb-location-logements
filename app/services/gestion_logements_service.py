"""
Logique metier des logements : F6, F7, F9 (Shirel).

Utilise app/database.py (client, db) de Nouha.
Collections : users, listings, bookings, reviews.
"""
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import HTTPException

from app.database import client, db


def _oid(value: str, champ: str) -> ObjectId:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=422, detail=f"{champ} invalide")


# --------------------------------------------------------------------------
# F6 - Publier un nouveau logement (C) - transaction : listings + users
# --------------------------------------------------------------------------
def f6_publier_logement(data: dict) -> dict:
    hote_id = _oid(data["hote_id"], "hote_id")

    def tx(session):
        hote = db.users.find_one({"_id": hote_id}, session=session)
        if not hote:
            raise HTTPException(status_code=404, detail="Hote introuvable")
        logement = {
            "titre": data["titre"],
            "ville": data["ville"],
            "description": data.get("description", ""),
            "adresse": data["adresse"],
            "capacite": data["capacite"],
            "prix_par_nuit": data["prix_par_nuit"],
            "equipements": sorted(set(data.get("equipements", []))),
            "photos": data.get("photos", []),                # URL uniquement
            "hote_id": hote_id,
            "hote_nom": f"{hote['prenom']} {hote['nom']}",   # Extended Reference
            "statut": "actif",
            "nb_reservations": 0,
            "note_moyenne": None,                            # Subset : vide au depart
            "nb_avis": 0,
            "derniers_avis": [],
        }
        res = db.listings.insert_one(logement, session=session)
        # Le compte devient hote s'il ne l'etait pas (ecriture dans 2 documents)
        db.users.update_one({"_id": hote_id}, {"$addToSet": {"roles": "host"}}, session=session)
        return res.inserted_id

    with client.start_session() as s:
        logement_id = s.with_transaction(tx)
    return {"logement_id": str(logement_id), "statut": "actif"}


# --------------------------------------------------------------------------
# F7 - Modifier tarifs, equipements, disponibilite d'un logement (U)
#      transaction si titre/ville changent (propagation vers bookings)
# --------------------------------------------------------------------------
CHAMPS_MODIFIABLES = {"titre", "ville", "description", "adresse", "capacite", "prix_par_nuit", "equipements", "photos", "statut"}


def f7_modifier_logement(logement_id: str, hote_id: str, modifs: dict) -> dict:
    lid, hid = _oid(logement_id, "logement_id"), _oid(hote_id, "hote_id")
    modifs = {k: v for k, v in modifs.items() if k in CHAMPS_MODIFIABLES}
    if not modifs:
        raise HTTPException(status_code=422, detail="Aucun champ modifiable fourni")
    if "equipements" in modifs:
        modifs["equipements"] = sorted(set(modifs["equipements"]))
    if "statut" in modifs and modifs["statut"] not in ("actif", "inactif"):
        raise HTTPException(status_code=422, detail="statut doit etre 'actif' ou 'inactif'")

    def tx(session):
        res = db.listings.update_one({"_id": lid, "hote_id": hid}, {"$set": modifs}, session=session)
        if res.matched_count == 0:
            raise HTTPException(status_code=404, detail="Logement introuvable pour cet hote")
        propage = 0
        # Copie Extended Reference a maintenir dans les reservations
        copie = {f"logement.{k}": modifs[k] for k in ("titre", "ville") if k in modifs}
        if copie:
            propage = db.bookings.update_many({"logement_id": lid}, {"$set": copie},
                                              session=session).modified_count
        return propage

    with client.start_session() as s:
        propage = s.with_transaction(tx)
    return {"logement_id": logement_id, "champs_modifies": sorted(modifs),
            "reservations_mises_a_jour": propage}


# --------------------------------------------------------------------------
# F9 - Supprimer un logement s'il n'a aucune reservation a venir (D)
#      transaction : listings + reviews + bookings
# --------------------------------------------------------------------------
def f9_supprimer_logement(logement_id: str, hote_id: str) -> dict:
    lid, hid = _oid(logement_id, "logement_id"), _oid(hote_id, "hote_id")
    maintenant = datetime.now(timezone.utc)

    def tx(session):
        # 1re ecriture sur le logement : entre en conflit avec une F3 concurrente
        # (qui incremente nb_reservations) -> l'une des deux transactions est annulee.
        res = db.listings.update_one({"_id": lid, "hote_id": hid},
                                     {"$set": {"statut": "en_suppression"}}, session=session)
        if res.matched_count == 0:
            raise HTTPException(status_code=404, detail="Logement introuvable pour cet hote")
        a_venir = db.bookings.count_documents(
            {"logement_id": lid, "statut": "confirmee", "date_depart": {"$gte": maintenant}},
            session=session)
        if a_venir:
            # L'exception annule la transaction : le statut revient a 'actif'
            raise HTTPException(status_code=409,
                                detail=f"{a_venir} reservation(s) a venir : suppression impossible")
        avis = db.reviews.delete_many({"logement_id": lid}, session=session).deleted_count
        resas = db.bookings.delete_many({"logement_id": lid}, session=session).deleted_count
        db.listings.delete_one({"_id": lid}, session=session)
        return {"avis_supprimes": avis, "reservations_supprimees": resas}

    with client.start_session() as s:
        bilan = s.with_transaction(tx)
    return {"logement_id": logement_id, "supprime": True, **bilan}
