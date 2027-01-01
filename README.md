# Location de logements - Projet MongoDB

Projet de M1 IBI & SBI, Université Paris 1, année 2026-2027.

Groupe : Nouha, Alisa, Shirel et Hiba

L'application est une API de location de logements de courte durée. Un hôte publie ses logements, un voyageur les recherche, réserve un séjour et laisse un avis une fois le séjour terminé.

Nous avons utilisé Python, FastAPI, PyMongo (le driver officiel) et MongoDB Atlas.

## Prérequis

- Python 3.13 ou 3.14 (les versions que nous avons utilisées)
- Git
- Un cluster MongoDB Atlas. Les transactions ont besoin d'un replica set, ce qui est le cas sur Atlas.

Dans Atlas, il faut créer un utilisateur dans Database Access et autoriser son adresse IP dans Network Access.

## Installation

```bash
git clone https://github.com/nouheee/projet-mongodb-location-logements.git
cd projet-mongodb-location-logements
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Sous Windows (PowerShell) :

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Il faut ensuite compléter le fichier `.env` avec ses propres identifiants Atlas :

- `MONGO_URI` : la chaîne de connexion du cluster
- `DB_NAME` : le nom de la base, `location_logements_demo`

Le fichier `.env` contient un mot de passe, il ne doit jamais être mis sur GitHub.

Pour vérifier la connexion :

```bash
python test_connection.py
```

## Chargement des données et des index

```bash
python scripts/seed_data.py
python -m scripts.creer_index
```

Le premier script vide la base puis crée 20 000 utilisateurs, 10 000 logements, 50 000 réservations et 30 000 avis. Il faut répondre `oui` pour confirmer. Le chargement prend 1 à 2 minutes sur Atlas.

Le deuxième script crée les 8 index. Il faut le relancer à chaque fois qu'on recharge les données, car le chargement supprime aussi les index.

Ne pas lancer `scripts/insert_test_data.py` sur cette base : c'est notre ancien petit jeu d'essai et il efface les données.

## Lancement

```bash
uvicorn app.main:app --reload
```

- API : http://127.0.0.1:8000
- Documentation Swagger : http://127.0.0.1:8000/docs

## Fonctionnalités

| ID | Fonctionnalité | CRUD | Route | Collections |
|---|---|---|---|---|
| F1 | Rechercher des logements disponibles | R | GET /listings/recherche | listings, bookings |
| F2 | Consulter la fiche d'un logement | R | GET /listings/{logement_id} | listings, users, reviews |
| F3 | Réserver un logement | C + U | POST /bookings | bookings, listings, users |
| F4 | Annuler une réservation | U | PATCH /bookings/{reservation_id}/annulation | bookings, listings |
| F5 | Lister les réservations d'un voyageur ou d'un hôte | R | GET /bookings/voyageur/{voyageur_id} et GET /bookings/hote/{hote_id} | bookings, listings |
| F6 | Publier un logement | C | POST /listings | listings, users |
| F7 | Modifier un logement | U | PATCH /listings/{logement_id} | listings, bookings |
| F8 | Déposer un avis après un séjour | C + U | POST /reviews | reviews, listings, bookings, users |
| F9 | Supprimer un logement | D | DELETE /listings/{logement_id}?hote_id=... | listings, reviews, bookings |
| F10 | Classement d'une ville et revenus d'un hôte | R (agrégation) | GET /stats/classement et GET /stats/hotes/{hote_id}/revenus | listings, bookings, users |

F3, F4, F6, F7, F8 et F9 utilisent une transaction, car elles peuvent modifier plusieurs documents qui doivent rester cohérents.

## Exemples d'appel

Les identifiants changent à chaque chargement des données. Pour en trouver :

- F1 donne des `ID_LOGEMENT` (champ `_id`) et des `ID_HOTE` (champ `hote_id`)
- F5 côté hôte donne des `ID_RESERVATION` (champ `_id`) et des `ID_VOYAGEUR` (champ `voyageur_id`)

On peut lancer les commandes dans un terminal (Git Bash sous Windows) ou faire les mêmes appels dans Swagger.

### F1 - Rechercher des logements

Le nom de la ville doit être écrit avec sa majuscule.

```bash
curl "http://127.0.0.1:8000/listings/recherche?ville=Lyon&date_arrivee=2027-07-12T00:00:00&date_depart=2027-07-14T00:00:00&nombre_voyageurs=2&prix_maximum=100&equipements=wifi&page=1&limite=10"
```

### F2 - Consulter la fiche d'un logement

```bash
curl "http://127.0.0.1:8000/listings/ID_LOGEMENT"
```

### F3 - Réserver un logement

```bash
curl -X POST "http://127.0.0.1:8000/bookings" -H "Content-Type: application/json" \
  -d '{"logement_id": "ID_LOGEMENT", "voyageur_id": "ID_VOYAGEUR", "date_arrivee": "2027-07-12T00:00:00", "date_depart": "2027-07-14T00:00:00", "nombre_voyageurs": 1}'
```

### F4 - Annuler une réservation

```bash
curl -X PATCH "http://127.0.0.1:8000/bookings/ID_RESERVATION/annulation"
```

### F5 - Lister les réservations

```bash
curl "http://127.0.0.1:8000/bookings/voyageur/ID_VOYAGEUR"
curl "http://127.0.0.1:8000/bookings/hote/ID_HOTE?statut=confirmee"
```

### F6 - Publier un logement

```bash
curl -X POST "http://127.0.0.1:8000/listings" -H "Content-Type: application/json" \
  -d '{"titre": "Studio calme", "ville": "Lyon", "adresse": "3 rue Neuve", "description": "Proche gare", "capacite": 2, "prix_par_nuit": 70, "equipements": ["wifi", "cuisine"], "photos": ["https://photos.example.com/1.jpg"], "hote_id": "ID_HOTE"}'
```

### F7 - Modifier un logement

```bash
curl -X PATCH "http://127.0.0.1:8000/listings/ID_LOGEMENT" -H "Content-Type: application/json" \
  -d '{"hote_id": "ID_HOTE", "prix_par_nuit": 85, "equipements": ["wifi", "parking"]}'
```

### F8 - Déposer un avis

La réservation doit être confirmée, terminée et ne pas avoir déjà un avis, sinon l'API répond 409.

```bash
curl -X POST "http://127.0.0.1:8000/reviews" -H "Content-Type: application/json" \
  -d '{"reservation_id": "ID_RESERVATION", "voyageur_id": "ID_VOYAGEUR", "note": 5, "commentaire": "Très bon séjour."}'
```

### F9 - Supprimer un logement

La suppression est refusée (409) s'il reste une réservation confirmée à venir.

```bash
curl -X DELETE "http://127.0.0.1:8000/listings/ID_LOGEMENT?hote_id=ID_HOTE"
```

### F10 - Classement et revenus

```bash
curl "http://127.0.0.1:8000/stats/classement?ville=Lyon&avis_minimum=3&limite=5"
curl "http://127.0.0.1:8000/stats/hotes/ID_HOTE/revenus"
```

Les réponses sont dans [docs/exemples_requetes.md](docs/exemples_requetes.md).

## Tests

```bash
python -m pytest tests -v
```

Les tests couvrent les 10 fonctionnalités. Ils créent leurs propres données et les suppriment à la fin.

## Mesures des index

```bash
python -m scripts.mesurer_index
```

Ce script lance `explain("executionStats")` avant et après la création des index. Les résultats sont dans [docs/mesures_index.md](docs/mesures_index.md).

## Organisation du projet

```
app/
  database.py      connexion à MongoDB
  main.py          lancement de l'API
  routes/          routes de l'API
  services/        requêtes MongoDB
scripts/
  seed_data.py     jeu de données
  creer_index.py   création des index
  mesurer_index.py mesures explain
tests/             tests des 10 fonctionnalités
docs/              exemples JSON, exemples de requêtes et mesures
```

## Problèmes fréquents

- Erreur `SSL handshake failed` : l'adresse IP n'est sûrement pas autorisée dans Network Access sur Atlas.
- Erreur `CERTIFICATE_VERIFY_FAILED` sur Mac : lancer le fichier `Install Certificates.command` qui se trouve dans le dossier Python des Applications.
- La recherche ne renvoie rien : vérifier la valeur de `DB_NAME` dans le fichier `.env` et la majuscule de la ville.
