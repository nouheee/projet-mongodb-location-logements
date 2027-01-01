from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import pytest
from bson import ObjectId
from fastapi.testclient import TestClient
from app.database import db
from app.main import app
from scripts.creer_index import creer_index

client = TestClient(app, raise_server_exceptions=False)

AUJOURDHUI = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
VILLE = "VilleTest" + str(ObjectId())
HOTE = str(ObjectId())
VOYAGEUR = str(ObjectId())
AUTRE = str(ObjectId())
ID_INCONNU = str(ObjectId())


@pytest.fixture(scope="module", autouse=True)
def preparer_donnees():
    creer_index()
    for identifiant, prenom in [(HOTE, "Hote"), (VOYAGEUR, "Voyageur"), (AUTRE, "Autre")]:
        db.users.insert_one({
            "_id": ObjectId(identifiant),
            "nom": "Test",
            "prenom": prenom,
            "email": prenom.lower() + "@example.com",
            "roles": ["traveler"]
        })

    yield

    logements = db.listings.distinct("_id", {"ville": VILLE})
    db.reviews.delete_many({"logement_id": {"$in": logements}})
    db.bookings.delete_many({"logement_id": {"$in": logements}})
    db.listings.delete_many({"ville": VILLE})
    db.users.delete_many({"_id": {"$in": [ObjectId(HOTE), ObjectId(VOYAGEUR), ObjectId(AUTRE)]}})


def date(jours):
    return (AUJOURDHUI + timedelta(days=jours)).isoformat()


def publier(hote=HOTE, prix=70):
    reponse = client.post("/listings", json={
        "titre": "Studio calme",
        "ville": VILLE,
        "adresse": "3 rue Neuve",
        "capacite": 2,
        "prix_par_nuit": prix,
        "equipements": ["wifi", "cuisine"],
        "hote_id": hote
    })
    assert reponse.status_code == 201
    return reponse.json()["logement_id"]


def reserver(logement, voyageur, debut, fin, personnes=1):
    return client.post("/bookings", json={
        "logement_id": logement,
        "voyageur_id": voyageur,
        "date_arrivee": date(debut),
        "date_depart": date(fin),
        "nombre_voyageurs": personnes
    })


def ajouter_sejour(logement, statut="confirmee", fin=-5, prix=210):
    resultat = db.bookings.insert_one({
        "logement_id": ObjectId(logement),
        "voyageur_id": ObjectId(VOYAGEUR),
        "logement": {"titre": "Studio calme", "ville": VILLE},
        "date_arrivee": AUJOURDHUI + timedelta(days=fin - 3),
        "date_depart": AUJOURDHUI + timedelta(days=fin),
        "nombre_voyageurs": 1,
        "prix_total": prix,
        "statut": statut
    })
    return str(resultat.inserted_id)


def donner_avis(reservation, note, voyageur=VOYAGEUR):
    return client.post("/reviews", json={
        "reservation_id": reservation,
        "voyageur_id": voyageur,
        "note": note,
        "commentaire": "Très bon séjour."
    })


def rechercher(prix_maximum, personnes=2, equipement="wifi"):
    return client.get("/listings/recherche", params={
        "ville": VILLE,
        "date_arrivee": date(40),
        "date_depart": date(43),
        "nombre_voyageurs": personnes,
        "prix_maximum": prix_maximum,
        "equipements": [equipement]
    })


def lire_logement(logement):
    return db.listings.find_one({"_id": ObjectId(logement)})


def test_f1_recherche():
    libre = publier(prix=61)
    occupe = publier(prix=60)
    reserver(occupe, VOYAGEUR, 41, 45)

    logements = rechercher(65).json()["logements"]
    assert len(logements) == 1
    assert logements[0]["_id"] == libre
    assert rechercher(65, equipement="piscine").json()["nombre_total"] == 0
    assert rechercher(65, personnes=3).json()["nombre_total"] == 0


def test_f1_logement_avec_avis():
    logement = publier(prix=10)
    donner_avis(ajouter_sejour(logement), 5)

    reponse = rechercher(10)
    assert reponse.status_code == 200
    assert reponse.json()["nombre_total"] == 1


def test_f2_fiche():
    logement = publier()
    donner_avis(ajouter_sejour(logement), 4)

    fiche = client.get("/listings/" + logement).json()
    assert fiche["hote"]["prenom"] == "Hote"
    assert fiche["note_moyenne"] == 4
    assert len(fiche["derniers_avis"]) == 1
    assert client.get("/listings/" + ID_INCONNU).status_code == 404


def test_f3_reserver():
    logement = publier()
    reponse = reserver(logement, VOYAGEUR, 10, 13)
    assert reponse.status_code == 201
    assert reponse.json()["prix_total"] == 210

    assert reserver(logement, AUTRE, 12, 15).status_code == 409
    assert reserver(logement, AUTRE, 13, 15).status_code == 201
    assert reserver(logement, AUTRE, 20, 22, personnes=9).status_code == 400
    assert reserver(ID_INCONNU, AUTRE, 20, 22).status_code == 404
    assert lire_logement(logement)["nb_reservations"] == 2


def test_f3_reservations_en_meme_temps():
    logement = publier()
    with ThreadPoolExecutor(5) as executor:
        reponses = list(executor.map(lambda i: reserver(logement, VOYAGEUR, 10, 12), range(5)))
    codes = [r.status_code for r in reponses]
    assert codes.count(201) == 1
    assert codes.count(409) == 4


def test_f4_annuler():
    logement = publier()
    reservation = reserver(logement, VOYAGEUR, 10, 13).json()["_id"]
    url = "/bookings/" + reservation + "/annulation"

    assert client.patch(url).json()["statut"] == "annulee"
    assert lire_logement(logement)["nb_reservations"] == 0
    assert client.patch(url).status_code == 409
    assert client.patch("/bookings/" + ID_INCONNU + "/annulation").status_code == 404
    assert reserver(logement, AUTRE, 10, 13).status_code == 201


def test_f5_lister():
    logement = publier(hote=AUTRE)
    reserver(logement, HOTE, 10, 12)
    reserver(logement, HOTE, 20, 22)

    reservations = client.get("/bookings/voyageur/" + HOTE).json()["reservations"]
    assert len(reservations) == 2
    assert reservations[0]["date_arrivee"] > reservations[1]["date_arrivee"]
    assert client.get("/bookings/hote/" + AUTRE).json()["nombre_reservations"] == 2
    assert client.get("/bookings/voyageur/abc").status_code == 400


def test_f6_publier():
    logement = publier()
    assert lire_logement(logement)["hote_nom"] == "Hote Test"
    assert "host" in db.users.find_one({"_id": ObjectId(HOTE)})["roles"]

    demande = {"titre": "Test", "ville": VILLE, "adresse": "Test", "capacite": 1, "prix_par_nuit": 10}
    assert client.post("/listings", json={**demande, "hote_id": ID_INCONNU}).status_code == 404
    assert client.post("/listings", json={**demande, "hote_id": "abc"}).status_code == 422


def test_f7_modifier():
    logement = publier()
    reservation = reserver(logement, VOYAGEUR, 10, 13).json()["_id"]
    url = "/listings/" + logement

    reponse = client.patch(url, json={"hote_id": HOTE, "titre": "Studio rénové", "prix_par_nuit": 85})
    assert reponse.status_code == 200
    assert reponse.json()["reservations_mises_a_jour"] == 1

    reservation = db.bookings.find_one({"_id": ObjectId(reservation)})
    assert reservation["logement"]["titre"] == "Studio rénové"
    assert reservation["prix_total"] == 210
    assert client.patch(url, json={"hote_id": AUTRE, "prix_par_nuit": 1}).status_code == 404
    assert client.patch(url, json={"hote_id": HOTE, "statut": "bizarre"}).status_code == 422


def test_f8_avis():
    logement = publier()
    sejour = ajouter_sejour(logement)
    reponse = donner_avis(sejour, 5)
    assert reponse.status_code == 201
    assert reponse.json()["note_moyenne"] == 5

    assert donner_avis(sejour, 1).status_code == 409
    assert donner_avis(ajouter_sejour(logement), 5, voyageur=AUTRE).status_code == 403
    assert donner_avis(ajouter_sejour(logement, statut="annulee"), 5).status_code == 409
    assert donner_avis(ajouter_sejour(logement, fin=20), 5).status_code == 409
    assert donner_avis(ID_INCONNU, 5).status_code == 404
    assert donner_avis(sejour, 6).status_code == 422

    for note in [4, 3, 2, 1, 3]:
        donner_avis(ajouter_sejour(logement), note)

    resultat = lire_logement(logement)
    assert resultat["nb_avis"] == 6
    assert db.reviews.count_documents({"logement_id": ObjectId(logement)}) == 6
    assert abs(resultat["note_moyenne"] - 3) < 0.03
    assert [avis["note"] for avis in resultat["derniers_avis"]] == [3, 1, 2, 3, 4]


def test_f8_avis_en_meme_temps():
    logement = publier()
    sejours = [ajouter_sejour(logement) for i in range(5)]
    with ThreadPoolExecutor(5) as executor:
        list(executor.map(lambda sejour: donner_avis(sejour, 4), sejours))

    resultat = lire_logement(logement)
    assert resultat["nb_avis"] == 5
    assert resultat["note_moyenne"] == 4


def test_f9_supprimer():
    logement = publier()
    donner_avis(ajouter_sejour(logement), 4)
    reservation = reserver(logement, VOYAGEUR, 10, 13).json()["_id"]
    url = "/listings/" + logement + "?hote_id=" + HOTE

    assert client.delete(url).status_code == 409
    assert lire_logement(logement)["statut"] == "actif"

    client.patch("/bookings/" + reservation + "/annulation")
    reponse = client.delete(url)
    assert reponse.status_code == 200
    assert reponse.json()["avis_supprimes"] == 1
    assert reponse.json()["reservations_supprimees"] == 2
    assert lire_logement(logement) is None


def test_f10_classement():
    logements = {}
    for note in [3, 5, 4]:
        logement = publier()
        logements[note] = logement
        for i in range(7):
            donner_avis(ajouter_sejour(logement), note)

    reponse = client.get("/stats/classement", params={"ville": VILLE, "avis_minimum": 7, "limite": 2})
    classement = reponse.json()["classement"]
    assert [l["_id"] for l in classement] == [logements[5], logements[4]]


def test_f10_revenus():
    hote = ObjectId()
    db.users.insert_one({"_id": hote, "nom": "Revenus", "prenom": "Hote", "roles": []})
    logement = publier(hote=str(hote))
    publier(hote=str(hote))
    ajouter_sejour(logement, prix=200)
    ajouter_sejour(logement, prix=100)
    ajouter_sejour(logement, prix=999, statut="annulee")
    ajouter_sejour(logement, prix=50, fin=20)

    revenus = client.get("/stats/hotes/" + str(hote) + "/revenus").json()
    db.users.delete_one({"_id": hote})

    assert revenus["nb_logements"] == 2
    assert revenus["nb_reservations"] == 3
    assert revenus["revenu_encaisse"] == 300
    assert revenus["revenu_a_venir"] == 50
    assert client.get("/stats/hotes/" + ID_INCONNU + "/revenus").status_code == 404
