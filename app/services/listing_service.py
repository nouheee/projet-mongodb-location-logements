
from app.database import db

# Accès aux collections MongoDB
listings_collection = db["listings"]
bookings_collection = db["bookings"]


def rechercher_logements(
    ville: str,
    date_arrivee,
    date_depart,
    nombre_voyageurs: int,
    prix_maximum: float = None,
    equipements: list = None,
    page: int = 1,
    limite: int = 10
):
    # 1. Construire les critères de recherche
    filtres = {
        "ville": {"$regex": ville, "$options": "i"},
        "capacite": {"$gte": nombre_voyageurs},
        "statut": "actif"
    }

    # 2. Ajouter le prix maximum
    if prix_maximum is not None:
        filtres["prix_par_nuit"] = {"$lte": prix_maximum}

    # 3. Ajouter les équipements souhaités
    if equipements:
        filtres["equipements"] = {"$all": equipements}

    # 4. Calculer le décalage pour la pagination
    decalage = (page - 1) * limite

    # 5. Récupérer les logements correspondants,
    # triés par prix croissant
    logements = list(
        listings_collection.find(filtres)
        .sort("prix_par_nuit", 1)
    )

    # 6. Éliminer les logements déjà réservés
    resultats = []

    for logement in logements:
        reservation_existante = bookings_collection.find_one({
            "logement_id": logement["_id"],
            "statut": "confirmee",
            "date_arrivee": {"$lt": date_depart},
            "date_depart": {"$gt": date_arrivee}
        })

        if reservation_existante is None:
            resultats.append(logement)

    # 7. Compter le nombre total de résultats disponibles
    nombre_total = len(resultats)

    # 8. Appliquer la pagination
    resultats = resultats[decalage:decalage + limite]

    return {
        "nombre_total": nombre_total,
        "page": page,
        "limite": limite,
        "nombre_resultats": len(resultats),
        "logements": resultats
    }
