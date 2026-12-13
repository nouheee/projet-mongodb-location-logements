
from bson import ObjectId
from app.database import db

# Accès aux collections MongoDB
listings_collection = db["listings"]
users_collection = db["users"]
reviews_collection = db["reviews"]


def obtenir_details_logement(logement_id: str):

    # 1. Vérifier que l'identifiant est valide
    if not ObjectId.is_valid(logement_id):
        return None

    # 2. Rechercher le logement
    logement = listings_collection.find_one({
        "_id": ObjectId(logement_id)
    })

    if logement is None:
        return None

    # 3. Rechercher les informations de l'hôte
    hote = users_collection.find_one({
        "_id": logement["hote_id"]
    })

    # 4. Récupérer les 5 avis les plus récents
    avis = list(
        reviews_collection.find({
            "logement_id": logement["_id"]
        })
        .sort("date_avis", -1)
        .limit(5)
    )

    # 5. Préparer les informations de l'hôte
    informations_hote = None

    if hote:
        informations_hote = {
            "id": str(hote["_id"]),
            "nom": hote.get("nom"),
            "prenom": hote.get("prenom")
        }

    # 6. Préparer les derniers avis
    derniers_avis = []

    for element in avis:
        derniers_avis.append({
            "note": element.get("note"),
            "commentaire": element.get("commentaire"),
            "date_avis": element.get("date_avis")
        })

    # 7. Construire la réponse
    return {
        "logement": {
            "_id": str(logement["_id"]),
            "titre": logement.get("titre"),
            "description": logement.get("description", ""),
            "ville": logement.get("ville"),
            "adresse": logement.get("adresse"),
            "capacite": logement.get("capacite"),
            "prix_par_nuit": logement.get("prix_par_nuit"),
            "equipements": logement.get("equipements", []),
            "photos": logement.get("photos", []),
            "hote_id": str(logement["hote_id"]),
            "statut": logement.get("statut")
        },
        "hote": informations_hote,
        "note_moyenne": logement.get("note_moyenne", 0),
        "derniers_avis": derniers_avis
    }
