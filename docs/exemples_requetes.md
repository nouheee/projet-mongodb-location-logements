# Exemples de requêtes et réponses F1 à F10

## F1 - Rechercher des logements disponibles

```http
GET /listings/recherche?ville=TestVille-6b37e84ecad37c88c7e172fb&date_arrivee=2027-02-10T00%3A00%3A00&date_depart=2027-02-13T00%3A00%3A00&nombre_voyageurs=2&prix_maximum=65&equipements=wifi
```

Réponse 200 :

```json
{
  "nombre_total": 1,
  "page": 1,
  "limite": 10,
  "nombre_resultats": 1,
  "logements": [
    {
      "_id": "6b37e84ecad37c88c7e17300",
      "titre": "Studio calme",
      "ville": "TestVille-6b37e84ecad37c88c7e172fb",
      "description": "",
      "adresse": "3 rue Neuve",
      "capacite": 2,
      "prix_par_nuit": 61.0,
      "equipements": [
        "cuisine",
        "wifi"
      ],
      "photos": [],
      "hote_id": "6b37e84ecad37c88c7e172fd",
      "hote_nom": "Hote Test",
      "statut": "actif",
      "nb_reservations": 0,
      "note_moyenne": null,
      "nb_avis": 0
    }
  ]
}
```

## F2 - Consulter la fiche d'un logement

```http
GET /listings/6b37e84ecad37c88c7e17306
```

Réponse 200 :

```json
{
  "logement": {
    "_id": "6b37e84ecad37c88c7e17306",
    "titre": "Studio calme",
    "description": "",
    "ville": "TestVille-6b37e84ecad37c88c7e172fb",
    "adresse": "3 rue Neuve",
    "capacite": 2,
    "prix_par_nuit": 70.0,
    "equipements": [
      "cuisine",
      "wifi"
    ],
    "photos": [],
    "hote_id": "6b37e84ecad37c88c7e172fd",
    "statut": "actif"
  },
  "hote": {
    "id": "6b37e84ecad37c88c7e172fd",
    "nom": "Test",
    "prenom": "Hote"
  },
  "note_moyenne": 4.0,
  "derniers_avis": [
    {
      "note": 4,
      "commentaire": "Très bon séjour.",
      "date_avis": "2027-01-01T17:54:23.026000"
    }
  ]
}
```

## F3 - Réserver un logement

```http
POST /bookings
{
  "logement_id": "6b37e84fcad37c88c7e17309",
  "voyageur_id": "6b37e84ecad37c88c7e172fe",
  "date_arrivee": "2027-01-11T00:00:00",
  "date_depart": "2027-01-14T00:00:00",
  "nombre_voyageurs": 1
}
```

Réponse 201 :

```json
{
  "logement_id": "6b37e84fcad37c88c7e17309",
  "voyageur_id": "6b37e84ecad37c88c7e172fe",
  "logement": {
    "titre": "Studio calme",
    "ville": "TestVille-6b37e84ecad37c88c7e172fb"
  },
  "date_arrivee": "2027-01-11T00:00:00",
  "date_depart": "2027-01-14T00:00:00",
  "nombre_voyageurs": 1,
  "prix_total": 210.0,
  "statut": "confirmee",
  "_id": "6b37e84fcad37c88c7e1730a"
}
```

## F4 - Annuler une réservation

```http
PATCH /bookings/6b37e84fcad37c88c7e1730f/annulation
```

Réponse 200 :

```json
{
  "_id": "6b37e84fcad37c88c7e1730f",
  "logement_id": "6b37e84fcad37c88c7e1730e",
  "voyageur_id": "6b37e84ecad37c88c7e172fe",
  "logement": {
    "titre": "Studio calme",
    "ville": "TestVille-6b37e84ecad37c88c7e172fb"
  },
  "date_arrivee": "2027-01-11T00:00:00",
  "date_depart": "2027-01-14T00:00:00",
  "nombre_voyageurs": 1,
  "prix_total": 210.0,
  "statut": "annulee"
}
```

## F5 - Lister les réservations d'un voyageur

```http
GET /bookings/voyageur/6b37e84ecad37c88c7e172fd
```

Réponse 200 :

```json
{
  "voyageur_id": "6b37e84ecad37c88c7e172fd",
  "nombre_reservations": 2,
  "reservations": [
    {
      "_id": "6b37e850cad37c88c7e17313",
      "logement_id": "6b37e850cad37c88c7e17311",
      "voyageur_id": "6b37e84ecad37c88c7e172fd",
      "logement": {
        "titre": "Studio calme",
        "ville": "TestVille-6b37e84ecad37c88c7e172fb"
      },
      "date_arrivee": "2027-01-21T00:00:00",
      "date_depart": "2027-01-23T00:00:00",
      "nombre_voyageurs": 1,
      "prix_total": 140.0,
      "statut": "confirmee"
    },
    {
      "_id": "6b37e850cad37c88c7e17312",
      "logement_id": "6b37e850cad37c88c7e17311",
      "voyageur_id": "6b37e84ecad37c88c7e172fd",
      "logement": {
        "titre": "Studio calme",
        "ville": "TestVille-6b37e84ecad37c88c7e172fb"
      },
      "date_arrivee": "2027-01-11T00:00:00",
      "date_depart": "2027-01-13T00:00:00",
      "nombre_voyageurs": 1,
      "prix_total": 140.0,
      "statut": "confirmee"
    }
  ]
}
```

## F5 - Lister les réservations d'un hôte

```http
GET /bookings/hote/6b37e84ecad37c88c7e172ff
```

Réponse 200 :

```json
{
  "hote_id": "6b37e84ecad37c88c7e172ff",
  "nombre_logements": 1,
  "nombre_reservations": 2,
  "reservations": [
    {
      "_id": "6b37e850cad37c88c7e17313",
      "logement_id": "6b37e850cad37c88c7e17311",
      "voyageur_id": "6b37e84ecad37c88c7e172fd",
      "logement": {
        "titre": "Studio calme",
        "ville": "TestVille-6b37e84ecad37c88c7e172fb"
      },
      "date_arrivee": "2027-01-21T00:00:00",
      "date_depart": "2027-01-23T00:00:00",
      "nombre_voyageurs": 1,
      "prix_total": 140.0,
      "statut": "confirmee"
    },
    {
      "_id": "6b37e850cad37c88c7e17312",
      "logement_id": "6b37e850cad37c88c7e17311",
      "voyageur_id": "6b37e84ecad37c88c7e172fd",
      "logement": {
        "titre": "Studio calme",
        "ville": "TestVille-6b37e84ecad37c88c7e172fb"
      },
      "date_arrivee": "2027-01-11T00:00:00",
      "date_depart": "2027-01-13T00:00:00",
      "nombre_voyageurs": 1,
      "prix_total": 140.0,
      "statut": "confirmee"
    }
  ]
}
```

## F6 - Publier un logement

```http
POST /listings
{
  "titre": "Studio calme",
  "ville": "TestVille-6b37e84ecad37c88c7e172fb",
  "adresse": "3 rue Neuve",
  "capacite": 2,
  "prix_par_nuit": 70,
  "equipements": [
    "wifi",
    "cuisine"
  ],
  "hote_id": "6b37e84ecad37c88c7e172fd"
}
```

Réponse 201 :

```json
{
  "logement_id": "6b37e850cad37c88c7e17314",
  "statut": "actif"
}
```

## F7 - Modifier un logement

```http
PATCH /listings/6b37e850cad37c88c7e17315
{
  "hote_id": "6b37e84ecad37c88c7e172fd",
  "titre": "Studio rénové",
  "prix_par_nuit": 85
}
```

Réponse 200 :

```json
{
  "logement_id": "6b37e850cad37c88c7e17315",
  "champs_modifies": [
    "prix_par_nuit",
    "titre"
  ],
  "reservations_mises_a_jour": 1
}
```

## F8 - Déposer un avis

```http
POST /reviews
{
  "reservation_id": "6b37e850cad37c88c7e17318",
  "voyageur_id": "6b37e84ecad37c88c7e172fe",
  "note": 5,
  "commentaire": "Très bon séjour."
}
```

Réponse 201 :

```json
{
  "avis_id": "6b37e850cad37c88c7e17319",
  "logement_id": "6b37e850cad37c88c7e17317",
  "note_moyenne": 5.0,
  "nb_avis": 1
}
```

## F9 - Supprimer un logement

```http
DELETE /listings/6b37e853cad37c88c7e1733b?hote_id=6b37e84ecad37c88c7e172fd
```

Réponse 200 :

```json
{
  "logement_id": "6b37e853cad37c88c7e1733b",
  "supprime": true,
  "avis_supprimes": 1,
  "reservations_supprimees": 2
}
```

## F10 - Classement d'une ville

```http
GET /stats/classement?ville=Lyon&avis_minimum=3&limite=2
```

Réponse 200 :

```json
{
  "ville": "Lyon",
  "avis_minimum": 3,
  "classement": [
    {
      "_id": "6b37e7e5db9db436ce609880",
      "titre": "Studio lumineux - Lyon",
      "prix_par_nuit": 85,
      "hote_nom": "Yanis Petit",
      "note_moyenne": 5.0,
      "nb_avis": 5
    },
    {
      "_id": "6b37e7e5db9db436ce609925",
      "titre": "Maison calme - Lyon",
      "prix_par_nuit": 105,
      "hote_nom": "Hugo Girard",
      "note_moyenne": 5.0,
      "nb_avis": 4
    }
  ]
}
```

## F10 - Revenus d'un hôte

```http
GET /stats/hotes/6b37e7e5db9db436ce605d2c/revenus
```

Réponse 200 :

```json
{
  "hote_id": "6b37e7e5db9db436ce605d2c",
  "hote": "Noah Martin",
  "nb_logements": 1,
  "nb_reservations": 5,
  "revenu_encaisse": 3510,
  "revenu_a_venir": 0,
  "logements": [
    {
      "_id": "6b37e7e5db9db436ce609748",
      "titre": "Chambre central - Lille",
      "ville": "Lille",
      "nb_reservations": 5,
      "revenu_encaisse": 3510,
      "revenu_a_venir": 0
    }
  ]
}
```

