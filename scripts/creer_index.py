from app.database import db

INDEX = [
    ("listings", "idx_recherche",
     [("ville", 1), ("statut", 1), ("prix_par_nuit", 1), ("capacite", 1)], False),
    ("listings", "idx_recherche_equipements",
     [("ville", 1), ("statut", 1), ("equipements", 1), ("prix_par_nuit", 1), ("capacite", 1)], False),
    ("listings", "idx_classement",
     [("ville", 1), ("statut", 1), ("note_moyenne", -1), ("nb_avis", -1)], False),
    ("listings", "idx_hote", [("hote_id", 1)], False),
    ("bookings", "idx_logement_dates",
     [("logement_id", 1), ("statut", 1), ("date_arrivee", 1), ("date_depart", 1)], False),
    ("bookings", "idx_voyageur", [("voyageur_id", 1), ("date_arrivee", -1)], False),
    ("reviews", "idx_logement_avis", [("logement_id", 1), ("date_avis", -1)], False),
    ("reviews", "idx_reservation_unique", [("reservation_id", 1)], True),
]


def creer_index():
    for collection, nom, champs, unique in INDEX:
        if unique:
            db[collection].create_index(champs, name=nom, unique=True)
        else:
            db[collection].create_index(champs, name=nom)


def supprimer_index():
    for collection, nom, champs, unique in INDEX:
        if nom in db[collection].index_information():
            db[collection].drop_index(nom)


if __name__ == "__main__":
    creer_index()
    for collection, nom, champs, unique in INDEX:
        print(collection, nom, champs)
