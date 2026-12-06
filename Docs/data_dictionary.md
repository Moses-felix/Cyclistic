# Data dictionary

*Version française : [dictionnaire_donnees.md](dictionnaire_donnees.md)*

## `Data Source/Cyclistic_trajets_agreges.csv` — one row per date × hour × rider type × bike type

| Column | Tableau label (FR) | Type | Description |
|---|---|---|---|
| ride_date | Date | date | trip start day (Chicago local time) |
| year | Année | integer | year of `ride_date` |
| month_num | N° du mois | integer | 1 to 12 |
| month | Mois | text | English name (January…), translated in Tableau with an alias (Janvier…) |
| day | Jour | text | English name (Monday…), translated with an alias (Lundi…) |
| hour | Heure | integer | start hour, 0 to 23 |
| member_casual | Type d'usager | text | `member` = annual member, `casual` = single ride or day pass |
| rideable_type | Type de vélo | text | `electric_bike`, `classic_bike` (and `electric_scooter` or `docked_bike` in some periods) |
| rides | Trajets | integer | number of trips in the row |
| total_minutes | Minutes totales | decimal | sum of trip durations in the row |
| source | Source des données | text | `Divvy` (real data) or `Démo` (simulated data from demo mode) |

**Tableau calculations**
- Trips = `SUM([rides])`.
- Average duration (min) = `SUM([total_minutes]) / SUM([rides])`. This is an average weighted by the number of trips; a simple average of the aggregated rows would be wrong.

## `Data Source/Cyclistic_qualite.csv` — one row per month

| Column | Description |
|---|---|
| mois | month, YYYYMM |
| lignes_lues | rows in the Divvy file |
| doublons | duplicated `ride_id` |
| valeurs_manquantes | missing rider type, bike type or timestamp |
| moins_1_min / plus_24_h | removed durations (under 1 minute / over 24 hours) |
| hors_mois | trips starting outside the file's month |
| trajets_conserves | trips kept (= sum of `rides` for the month) |

## Source
The monthly Divvy files are published at https://divvy-tripdata.s3.amazonaws.com by Lyft Bikes and Scooters, LLC, under the *Divvy Data License Agreement* (https://divvybikes.com/data-license-agreement).

The raw files also contain stations and GPS coordinates. Those columns are not used here; stations are a possible next step for the dashboard.
