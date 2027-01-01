# Mesures explain avant / après index

Date : 01/01/2027, base location_logements_demo

| F | Requête | Retournés | Docs avant | Docs après | ms avant | ms après | Plan avant | Plan après | Index utilisé |
|---|---|---|---|---|---|---|---|---|---|
| F1 | Recherche, ville en regex | 345 | 10000 | 345 | 13 | 26 | COLLSCAN | IXSCAN | idx_recherche |
| F1 | Recherche, ville exacte | 345 | 10000 | 345 | 10 | 1 | COLLSCAN | IXSCAN | idx_recherche |
| F1 | Recherche, ville exacte + équipements | 51 | 10000 | 122 | 14 | 1 | COLLSCAN | IXSCAN | idx_recherche_equipements |
| F1, F3 | Disponibilité d'un logement | 0 | 50000 | 0 | 33 | 0 | COLLSCAN | IXSCAN | idx_logement_dates |
| F2 | 5 derniers avis d'un logement | 5 | 30000 | 5 | 18 | 0 | COLLSCAN | IXSCAN | idx_logement_avis |
| F5 | Réservations d'un voyageur | 11 | 50000 | 11 | 29 | 0 | COLLSCAN | IXSCAN | idx_voyageur |
| F5 | Logements d'un hôte | 8 | 10000 | 8 | 8 | 0 | COLLSCAN | IXSCAN | idx_hote |
| F5 | Réservations des logements d'un hôte | 40 | 50000 | 40 | 33 | 0 | COLLSCAN | IXSCAN | idx_logement_dates |
| F8 | Avis déjà déposé pour une réservation | 0 | 30000 | 0 | 22 | 0 | COLLSCAN | IXSCAN | idx_reservation_unique |
| F10 | Classement d'une ville | 10 | 10000 | 10 | 10 | 0 | COLLSCAN | IXSCAN | idx_classement |
| F10 | Revenus d'un hôte | 8 | 410000 | 48 | 262 | 2 | COLLSCAN | IXSCAN | idx_hote, idx_logement_dates |
