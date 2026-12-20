"""
Jeu de donnees de demonstration (Etape 3 - Shirel).

Rejouable : vide puis remplit users, listings, bookings, reviews.
Graine fixe -> memes donnees a chaque execution.

Usage :
    python scripts/seed_data.py                 # charge MongoDB (.env)
    python scripts/seed_data.py --export-only   # genere sans MongoDB + exemples JSON
"""
import argparse
import json
import os
import random
from datetime import datetime, timedelta, timezone

from bson import ObjectId, json_util

SEED = 2026
N_USERS, N_LISTINGS, BOOKINGS_PER_LISTING, N_REVIEWS = 20_000, 10_000, 5, 30_000
TODAY = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=None)

PRENOMS = ["Claire", "Lea", "Hugo", "Nina", "Karim", "Sofia", "Lucas", "Amel", "Paul", "Ines",
           "Yanis", "Chloe", "Adam", "Manon", "Omar", "Julie", "Theo", "Sarah", "Noah", "Lina"]
NOMS = ["Martin", "Bernard", "Dubois", "Moreau", "Laurent", "Simon", "Michel", "Lefevre",
        "Garcia", "Roux", "Fontaine", "Benali", "Haddad", "Petit", "Girard", "Andre"]
VILLES = ["Paris", "Lyon", "Marseille", "Bordeaux", "Lille", "Nantes", "Nice", "Toulouse",
          "Strasbourg", "Montpellier", "Rennes", "Grenoble"]
TYPES = ["Studio", "Appartement", "Maison", "Loft", "Chambre", "Villa"]
ADJ = ["lumineux", "calme", "cosy", "moderne", "charmant", "spacieux", "central"]
EQUIPEMENTS = ["wifi", "cuisine", "lave-linge", "parking", "climatisation", "chauffage", "balcon",
               "piscine", "television", "lave-vaisselle", "jardin", "ascenseur", "animaux acceptes",
               "bureau", "cafetiere", "seche-cheveux", "fer a repasser", "barbecue", "lit bebe", "terrasse"]
COMMENTAIRES = ["Tres bon sejour, logement conforme.", "Hote reactif, quartier agreable.",
                "Propre et bien equipe.", "Un peu bruyant mais correct.", "Parfait pour un week-end.",
                "Rapport qualite/prix excellent.", "Je recommande.", "Quelques details a ameliorer."]


def generate():
    rnd = random.Random(SEED)

    users = []
    for i in range(N_USERS):
        p, n = rnd.choice(PRENOMS), rnd.choice(NOMS)
        users.append({"_id": ObjectId(), "nom": n, "prenom": p,
                      "email": f"{p}.{n}{i}@example.com".lower(),
                      "telephone": "06" + "".join(rnd.choice("0123456789") for _ in range(8)),
                      "roles": ["traveler"],
                      "date_inscription": TODAY - timedelta(days=rnd.randint(30, 700))})

    host_idx = rnd.sample(range(N_USERS), N_LISTINGS // 2)  # 5 000 hotes, plusieurs logements chacun
    for i in host_idx:
        users[i]["roles"].append("host")
    hosts = [users[i] for i in host_idx]

    listings = []
    for _ in range(N_LISTINGS):
        h = rnd.choice(hosts)
        ville = rnd.choice(VILLES)
        listings.append({
            "_id": ObjectId(),
            "titre": f"{rnd.choice(TYPES)} {rnd.choice(ADJ)} - {ville}",
            "ville": ville,
            "description": f"{rnd.choice(TYPES)} {rnd.choice(ADJ)} a {ville}, ideal pour un sejour de courte duree.",
            "adresse": f"{rnd.randint(1, 120)} rue {rnd.choice(NOMS)}, {ville}",
            "capacite": rnd.randint(1, 8),
            "prix_par_nuit": rnd.randrange(30, 301, 5),
            "equipements": rnd.sample(EQUIPEMENTS, rnd.randint(3, 12)),
            "photos": [f"https://photos.example.com/logements/{len(listings)}/{k}.jpg"
                       for k in range(1, rnd.randint(2, 5))],   # URL seulement
            "hote_id": h["_id"],
            "hote_nom": f"{h['prenom']} {h['nom']}",          # Extended Reference
            "statut": "actif",
            "nb_reservations": 0,
            "note_moyenne": None,
            "nb_avis": 0,
            "derniers_avis": [],                              # Subset
        })

    bookings = []
    for l in listings:
        cur = TODAY - timedelta(days=330) + timedelta(days=rnd.randint(0, 120))
        for _ in range(BOOKINGS_PER_LISTING):
            nuits = rnd.randint(2, 10)
            arrivee, depart = cur, cur + timedelta(days=nuits)
            cur = depart + timedelta(days=rnd.randint(1, 60))  # pas de chevauchement
            voy = users[rnd.randrange(N_USERS)]
            while voy["_id"] == l["hote_id"]:
                voy = users[rnd.randrange(N_USERS)]
            statut = "annulee" if rnd.random() < 0.10 else "confirmee"
            bookings.append({
                "_id": ObjectId(),
                "logement_id": l["_id"],
                "voyageur_id": voy["_id"],
                "logement": {"titre": l["titre"], "ville": l["ville"]},   # Extended Reference
                "date_arrivee": arrivee,
                "date_depart": depart,
                "nombre_voyageurs": rnd.randint(1, l["capacite"]),
                "prix_total": nuits * l["prix_par_nuit"],
                "statut": statut,
            })
            if statut == "confirmee":
                l["nb_reservations"] += 1

    # Avis : seulement sur sejours confirmes et termines, un par reservation
    eligibles = [b for b in bookings if b["statut"] == "confirmee" and b["date_depart"] < TODAY]
    eligibles = rnd.sample(eligibles, min(N_REVIEWS, len(eligibles)))
    prenom_de = {u["_id"]: u["prenom"] for u in users}
    by_listing = {l["_id"]: l for l in listings}
    reviews = []
    for b in eligibles:
        reviews.append({
            "_id": ObjectId(),
            "logement_id": b["logement_id"],
            "reservation_id": b["_id"],
            "voyageur_id": b["voyageur_id"],
            "note": rnd.choices([1, 2, 3, 4, 5], weights=[2, 4, 12, 35, 47])[0],
            "commentaire": rnd.choice(COMMENTAIRES),
            "date_avis": b["date_depart"] + timedelta(days=rnd.randint(1, 5)),
        })

    # Valeurs derivees (note, nb_avis, 5 derniers avis) coherentes avec reviews
    groupes = {}
    for r in reviews:
        groupes.setdefault(r["logement_id"], []).append(r)
    for lid, rs in groupes.items():
        l = by_listing[lid]
        rs.sort(key=lambda r: r["date_avis"], reverse=True)
        l["nb_avis"] = len(rs)
        l["note_moyenne"] = round(sum(r["note"] for r in rs) / len(rs), 2)
        l["derniers_avis"] = [{"avis_id": r["_id"], "auteur": prenom_de[r["voyageur_id"]],
                               "note": r["note"], "commentaire": r["commentaire"],
                               "date_avis": r["date_avis"]} for r in rs[:5]]
    return users, listings, bookings, reviews


def export_examples(users, listings, bookings, reviews, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    l = next(x for x in listings if x["nb_avis"] >= 5)
    b = next(x for x in bookings if x["logement_id"] == l["_id"])
    u = next(x for x in users if x["_id"] == l["hote_id"])
    r = next(x for x in reviews if x["logement_id"] == l["_id"])
    for name, doc in (("users", u), ("listings", l), ("bookings", b), ("reviews", r)):
        with open(os.path.join(out_dir, f"{name}.json"), "w", encoding="utf-8") as f:
            f.write(json_util.dumps(doc, indent=2, ensure_ascii=False,
                                    json_options=json_util.RELAXED_JSON_OPTIONS))


def load(db, users, listings, bookings, reviews):
    for name, docs in (("users", users), ("listings", listings),
                       ("bookings", bookings), ("reviews", reviews)):
        db[name].drop()
        for i in range(0, len(docs), 5000):
            db[name].insert_many(docs[i:i + 5000], ordered=False)
        print(f"{name}: {len(docs)} documents")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--export-only", action="store_true")
    args = ap.parse_args()
    data = generate()
    export_examples(*data, os.path.join(os.path.dirname(__file__), "..", "docs", "exemples_json"))
    if not args.export_only:
        from dotenv import load_dotenv
        from pymongo import MongoClient
        load_dotenv()
        print("ATTENTION : la base", os.environ.get("DB_NAME", "location_logements_demo"), "va etre videe.")
        if input("Continuer ? (oui/non) ") != "oui":
            raise SystemExit
        client = MongoClient(os.environ["MONGO_URI"])
        load(client[os.environ.get("DB_NAME", "location_logements_demo")], *data)
