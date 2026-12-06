# Dictionnaire de données

*English version: [data_dictionary.md](data_dictionary.md)*

## `Data Source/Cyclistic_trajets_agreges.csv` — une ligne par date × heure × type d'usager × type de vélo

| Colonne | Libellé Tableau | Type | Description |
|---|---|---|---|
| ride_date | Date | date | jour de départ (heure locale de Chicago) |
| year | Année | entier | année de `ride_date` |
| month_num | N° du mois | entier | 1 à 12 |
| month | Mois | texte | nom anglais (January…), traduit dans Tableau par un alias (Janvier…) |
| day | Jour | texte | nom anglais (Monday…), traduit par un alias (Lundi…) |
| hour | Heure | entier | heure de départ, 0 à 23 |
| member_casual | Type d'usager | texte | `member` = abonné annuel, `casual` = trajet à l'unité ou pass journée |
| rideable_type | Type de vélo | texte | `electric_bike`, `classic_bike` (et `electric_scooter` ou `docked_bike` selon les périodes) |
| rides | Trajets | entier | nombre de trajets de la ligne |
| total_minutes | Minutes totales | décimal | somme des durées des trajets de la ligne |
| source | Source des données | texte | `Divvy` (vraies données) ou `Démo` (données simulées livrées avec le projet) |

**Calculs Tableau**
- Trajets = `SUM([rides])`.
- Durée moyenne (min) = `SUM([total_minutes]) / SUM([rides])`. C'est une moyenne pondérée par le nombre de trajets ; une moyenne simple des lignes agrégées serait fausse.

## `Data Source/Cyclistic_qualite.csv` — une ligne par mois

| Colonne | Description |
|---|---|
| mois | AAAAMM |
| lignes_lues | lignes du fichier Divvy |
| doublons | `ride_id` en double |
| valeurs_manquantes | type d'usager, type de vélo ou horodatage manquant |
| moins_1_min / plus_24_h | durées écartées |
| hors_mois | départs en dehors du mois du fichier |
| trajets_conserves | trajets gardés (= somme de `rides` pour le mois) |

## Source
Les fichiers mensuels Divvy sont publiés sur https://divvy-tripdata.s3.amazonaws.com par Lyft Bikes and Scooters, LLC, sous licence *Divvy Data License Agreement* (https://divvybikes.com/data-license-agreement).

Les fichiers bruts contiennent aussi les stations et les coordonnées GPS. Ces colonnes ne sont pas utilisées ici : les stations sont une piste d'évolution du tableau de bord.
