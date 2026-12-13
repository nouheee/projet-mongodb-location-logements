
from datetime import datetime, timezone
from app.database import db

# Nettoyer les anciennes données de test
db["users"].delete_many({})
db["listings"].delete_many({})
db["bookings"].delete_many({})
db["reviews"].delete_many({})

# 1. Créer un utilisateur hôte
hote_id = db["users"].insert_one({
    "nom": "Dupont",
    "prenom": "Marie",
    "email": "marie@example.com",
    "roles": ["host"]
}).inserted_id

# 2. Créer des logements
logements = [
    {
        "titre": "Appartement lumineux",
        "ville": "Paris",
        "capacite": 4,
        "prix_par_nuit": 85,
        "equipements": ["Wi-Fi", "Cuisine"],
        "hote_id": hote_id,
        "statut": "actif"
    },
    {
        "titre": "Studio moderne",
        "ville": "Paris",
        "capacite": 2,
        "prix_par_nuit": 70,
        "equipements": ["Wi-Fi"],
        "hote_id": hote_id,
        "statut": "actif"
    },
    {
        "titre": "Maison avec jardin",
        "ville": "Bordeaux",
        "capacite": 5,
        "prix_par_nuit": 120,
        "equipements": ["Wi-Fi", "Jardin"],
        "hote_id": hote_id,
        "statut": "actif"
    }
]

ids = db["listings"].insert_many(logements).inserted_ids

# 3. Réserver le premier logement du 10 au 15 juillet 2027
db["bookings"].insert_one({
    "logement_id": ids[0],
    "voyageur_id": hote_id,
    "date_arrivee": datetime(2027, 7, 10, tzinfo=timezone.utc),
    "date_depart": datetime(2027, 7, 15, tzinfo=timezone.utc),
    "nombre_voyageurs": 2,
    "prix_total": 425,
    "statut": "confirmee"
})

print("Données de test insérées avec succès !")
