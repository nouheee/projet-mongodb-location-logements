
import os
from dotenv import load_dotenv
from pymongo import MongoClient

# Charger les informations du fichier .env
load_dotenv()

# Récupérer l'adresse MongoDB
uri = os.getenv("MONGO_URI")

# Se connecter à MongoDB Atlas
client = MongoClient(uri, serverSelectionTimeoutMS=5000)

try:
    client.admin.command("ping")
    print("Connexion réussie à MongoDB Atlas !")
except Exception as e:
    print("Erreur de connexion :", e)
finally:
    client.close()
