
import os
from dotenv import load_dotenv
from pymongo import MongoClient

# Charger les variables du fichier .env
load_dotenv()

# Récupérer l'adresse de connexion
MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise ValueError("MONGO_URI est introuvable dans le fichier .env")

# Créer le client MongoDB
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)

# Sélectionner la base de données
db = client[os.getenv("DB_NAME", "location_logements")]