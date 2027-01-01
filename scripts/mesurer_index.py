import re
from datetime import datetime, timedelta
from statistics import median
from app.database import db
from app.services.stats_service import pipeline_classement, pipeline_revenus
from scripts.creer_index import creer_index, supprimer_index


def valeur_la_plus_frequente(collection, champ):
    resultat = list(db[collection].aggregate([
        {"$group": {"_id": "$" + champ, "total": {"$sum": 1}}},
        {"$sort": {"total": -1, "_id": 1}},
        {"$limit": 1}
    ]))
    return resultat[0]["_id"]


def preparer_requetes():
    aujourdhui = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    hote = valeur_la_plus_frequente("listings", "hote_id")
    voyageur = valeur_la_plus_frequente("bookings", "voyageur_id")
    logement = valeur_la_plus_frequente("reviews", "logement_id")
    logements_hote = db.listings.distinct("_id", {"hote_id": hote})
    reservation_sans_avis = db.bookings.find_one({"statut": "annulee"})["_id"]

    recherche = {"ville": "Lyon", "capacite": {"$gte": 2}, "statut": "actif", "prix_par_nuit": {"$lte": 150}}
    recherche_regex = {**recherche, "ville": {"$regex": "Lyon", "$options": "i"}}
    recherche_equipements = {**recherche, "equipements": {"$all": ["wifi", "cuisine"]}}
    chevauchement = {
        "logement_id": logement,
        "statut": "confirmee",
        "date_arrivee": {"$lt": aujourdhui + timedelta(days=190)},
        "date_depart": {"$gt": aujourdhui + timedelta(days=183)}
    }

    return [
        ("F1", "Recherche, ville en regex",
         {"find": "listings", "filter": recherche_regex, "sort": {"prix_par_nuit": 1}}),
        ("F1", "Recherche, ville exacte",
         {"find": "listings", "filter": recherche, "sort": {"prix_par_nuit": 1}}),
        ("F1", "Recherche, ville exacte + équipements",
         {"find": "listings", "filter": recherche_equipements, "sort": {"prix_par_nuit": 1}}),
        ("F1, F3", "Disponibilité d'un logement",
         {"find": "bookings", "filter": chevauchement, "limit": 1}),
        ("F2", "5 derniers avis d'un logement",
         {"find": "reviews", "filter": {"logement_id": logement}, "sort": {"date_avis": -1}, "limit": 5}),
        ("F5", "Réservations d'un voyageur",
         {"find": "bookings", "filter": {"voyageur_id": voyageur}, "sort": {"date_arrivee": -1}}),
        ("F5", "Logements d'un hôte",
         {"find": "listings", "filter": {"hote_id": hote}}),
        ("F5", "Réservations des logements d'un hôte",
         {"find": "bookings", "filter": {"logement_id": {"$in": logements_hote}}, "sort": {"date_arrivee": -1}}),
        ("F8", "Avis déjà déposé pour une réservation",
         {"find": "reviews", "filter": {"reservation_id": reservation_sans_avis}, "limit": 1}),
        ("F10", "Classement d'une ville",
         {"aggregate": "listings", "pipeline": pipeline_classement("Lyon", 3, 10), "cursor": {}}),
        ("F10", "Revenus d'un hôte",
         {"aggregate": "listings", "pipeline": pipeline_revenus(hote, aujourdhui), "cursor": {}}),
    ]


def lire_explain(resultat):
    if "stages" not in resultat:
        stats = resultat["executionStats"]
        return stats["totalDocsExamined"], stats["nReturned"], stats["executionTimeMillis"]

    docs = 0
    temps = 0
    for etape in resultat["stages"]:
        if "$cursor" in etape:
            docs += etape["$cursor"]["executionStats"]["totalDocsExamined"]
        else:
            docs += int(etape.get("totalDocsExamined", 0))
        temps = max(temps, int(etape.get("executionTimeMillisEstimate", 0)))
    return docs, int(resultat["stages"][-1]["nReturned"]), temps


def lire_plan(resultat):
    if "stages" not in resultat:
        texte = str(resultat["queryPlanner"]["winningPlan"])
    else:
        texte = ""
        for etape in resultat["stages"]:
            if "$cursor" in etape:
                texte += str(etape["$cursor"]["queryPlanner"]["winningPlan"])
            texte += str(etape.get("indexesUsed", ""))

    index = []
    for nom in re.findall(r"idx_\w+", texte):
        if nom not in index:
            index.append(nom)

    plan = "COLLSCAN" if "COLLSCAN" in texte else "IXSCAN"
    return plan, ", ".join(index)


def mesurer(requete):
    db.command("explain", requete, verbosity="executionStats")
    temps = []
    for i in range(5):
        resultat = db.command("explain", requete, verbosity="executionStats")
        docs, retournes, ms = lire_explain(resultat)
        temps.append(ms)

    plan, index = lire_plan(resultat)
    return docs, retournes, median(temps), plan, index


if __name__ == "__main__":
    requetes = preparer_requetes()

    supprimer_index()
    try:
        avant = [mesurer(requete) for f, nom, requete in requetes]
    finally:
        creer_index()
    apres = [mesurer(requete) for f, nom, requete in requetes]

    lignes = [
        "# Mesures explain avant / après index",
        "",
        "Date : " + datetime.now().strftime("%d/%m/%Y") + ", base " + db.name,
        "",
        "| F | Requête | Retournés | Docs avant | Docs après | ms avant | ms après | Plan avant | Plan après | Index utilisé |",
        "|---|---|---|---|---|---|---|---|---|---|"
    ]
    for (f, nom, requete), a, b in zip(requetes, avant, apres):
        lignes.append(f"| {f} | {nom} | {b[1]} | {a[0]} | {b[0]} | {a[2]} | {b[2]} | {a[3]} | {b[3]} | {b[4]} |")

    print("\n".join(lignes))
    with open("docs/mesures_index.md", "w", encoding="utf-8") as fichier:
        fichier.write("\n".join(lignes) + "\n")
