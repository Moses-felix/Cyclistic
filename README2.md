# Cyclistic — Customer Analysis (Tableau, French-language dashboard)

*Version française : [README.md](README.md)*

**Live dashboard: [Tableau Public](https://public.tableau.com/views/Cyclistic_analyse_clients_FR/Analyseclients)**

**Business question**: how do annual members and casual riders use bike-share differently?

This Tableau dashboard uses the **real Divvy data** from Chicago for the last 12 months (currently Nov 2025 – Oct 2026: 6.1 million trips). A Python pipeline downloads, cleans and aggregates the trips, and a scheduled task keeps everything up to date: new month, `.twbx` workbooks, OneDrive copy.

The dashboard itself is in French. The English PDF (`Docs/Documentation_Cyclistic_EN.pdf`) explains it and translates the labels.

> Original design: **Jhermien Paul Alejandria** (*Cyclistic Bike-Share Customer Dashboard*, Google Data Analytics case study).
> Adaptation, French translation, data pipeline, KPI fixes and automation: **Moise Hounmenou**.
> Data: Divvy / Lyft Bikes and Scooters, LLC, under the *Divvy Data License Agreement*.

## Key findings (Nov 2025 – Oct 2026)

| | Members | Casual riders |
|---|---|---|
| Share of trips | 65% | 35% |
| Average trip duration | 12.1 min | 18.0 min |
| Busiest day | Tuesday | Saturday |
| Weekend share of their trips | 24% | 38% |
| Hourly pattern | morning peak at 8 am + evening peak at 5 pm | builds up through the afternoon to 5 pm |

Summer (June–August) accounts for 40% of trips and winter for 8%. Electric bikes carry 71% of trips.

## 1. First run (10 minutes)

The workbooks ship with the Divvy data already loaded: the bottom-left corner of the dashboard reads "Données Divvy (Chicago) : …". If it reads "DONNÉES DE DÉMONSTRATION" (demo data), load the real data:

1. Install the dependencies once, from a terminal in `Code`:
   ```bat
   D:\A_PROJET\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. Open `Code\Mise_a_jour_donnees_Cyclistic.ipynb` and choose *Run All*. The notebook downloads 12 months of data (about 350 MB of zip files, deleted after processing). Allow 3 to 6 minutes.
3. Update the workbooks **without Tableau**. With Tableau closed, from a terminal in `Code`:
   ```bat
   python actualiser_twbx.py "..\Cyclistic_analyse_clients_FR.twbx" "..\Data Source\Cyclistic_trajets_agreges.csv"
   python actualiser_twbx.py "..\Cyclistic_analyse_clients_FR_presentation_1920x1080.twbx" "..\Data Source\Cyclistic_trajets_agreges.csv"
   ```
   The script updates the extract and the period label. It does nothing if the workbook is already up to date. It still runs when the workbook was re-saved in Tableau after the CSV but shows an outdated period.

   Alternatively, **in Tableau**: *Data → Trajets Divvy agrégés → Edit Connection* → `Data Source\Cyclistic_trajets_agreges.csv`, then *Data → Refresh*. The period label is not updated that way.
4. Open **`Cyclistic_analyse_clients_FR.twbx`** in Tableau Desktop **Public Edition**.
5. Take the screenshots (see `Ecrans/LISEZMOI.md`), then rebuild the French and English PDF documentation:
   ```bat
   python Docs\construire_documentation.py
   ```

## 2. Contents

```
Cyclistic_dashboard/
├── Cyclistic_analyse_clients_FR.twbx       ← 1280 × 720 workbook: publish this one on Tableau Public
├── Cyclistic_analyse_clients_FR_presentation_1920x1080.twbx  ← same workbook, full-screen Full HD
├── README.md · README2.md                  ← French and English readme
├── Code/
│   ├── Mise_a_jour_donnees_Cyclistic.ipynb ← new Divvy months → cleaning → aggregation → checks → write
│   ├── divvy.py                            ← download, cleaning, aggregation, 11 checks, demo mode
│   ├── run_notebook.py                     ← runs the notebook without Jupyter (--set, --simulation)
│   ├── actualiser_twbx.py                  ← updates the extract and period label INSIDE the .twbx (Hyper API)
│   ├── creer_version_presentation.py       ← builds the 1920 × 1080 version from the 1280 × 720 workbook
│   ├── cron_cyclistic.bat                  ← daily task: notebook → .twbx → OneDrive copy
│   ├── installer_tache_planifiee.bat       ← creates the Windows task (every day at 00:30)
│   └── requirements.txt
├── Data Source/
│   ├── Cyclistic_trajets_agreges.csv       ← table read by Tableau
│   ├── Cyclistic_qualite.csv               ← rows read / removed / kept per month
│   ├── Brut/                               ← monthly cache (excluded from OneDrive and Git)
│   └── Sauvegardes/                        ← backups
├── Docs/
│   ├── Documentation_Cyclistic_FR.pdf · Documentation_Cyclistic_EN.pdf · construire_documentation.py
│   ├── dictionnaire_donnees.md · choix_et_corrections.md · guide_publication.md   (FR)
│   └── data_dictionary.md · design_choices_and_fixes.md · publishing_guide.md      (EN)
├── Ecrans/        ← your screenshots (see Ecrans/LISEZMOI.md)
├── Images/        ← photo, logo and dashboard background
├── Fonds/         ← original background PowerPoint
├── Portfolio/     ← project card, embed code, FR and EN texts
└── Automatisation/← GitHub Actions + Google Sheets (online refresh, PC off)
```

## 3. Automatic refresh (scheduled task)

1. In `Code\cron_cyclistic.bat`, edit the **A ADAPTER** ("to adapt") section:
   - `PYTHON`: path to your venv;
   - `DOSSIER_ONEDRIVE`: `Fichier_Tableau` by default.
2. Dry run without writing anything: `cron_cyclistic.bat --simulation`, then read `Code\log_cyclistic.txt`.
3. Double-click `installer_tache_planifiee.bat`: the "Tableau - Cyclistic" task will run every day at 00:30.

Divvy publishes a new month around the 5th of the following month. On other days, the notebook reports "Aucun nouveau mois : rien à faire" (no new month) and stops within seconds.

When a new month arrives, the task runs three steps:
- it downloads that month only (the others are cached) and drops the oldest one;
- it updates both `.twbx` files;
- it copies `Data Source` to `%OneDrive%\Fichier_Tableau\Cyclistic_dashboard\Data Source`.

You then need to republish to Tableau Public (*Server → Tableau Public → Save*) and run `Docs\construire_documentation.py` again so the PDF figures follow. To remove the manual republishing step, see the Google Sheets option in `Docs/publishing_guide.md`.

## 4. Two dashboard sizes
- **1280 × 720** (`Cyclistic_analyse_clients_FR.twbx`): the version to **publish on Tableau Public**. It fits entirely on a laptop screen.
- **1920 × 1080** (`…_presentation_1920x1080.twbx`): the version for **presentation mode** (F7) on a Full HD screen, in interviews or meetings. It fills the screen.

A fixed-size dashboard does not scale up by itself in presentation mode, hence the two files. The scheduled task updates both.

**After editing the 1280 × 720 workbook in Tableau**, rebuild the presentation version:
```bat
python creer_version_presentation.py
```
The script takes the 1280 × 720 workbook, sets the fixed size to 1920 × 1080 and scales every font by 1.5. Dashboard zones are stored in relative coordinates, so the layout follows. Open the result once in Tableau to check that no text is cut off.

For a screen with another resolution, choose *Dashboard → Size* and a fixed size equal to the screen resolution. Keep the 16:9 ratio (for example 1600 × 900 or 2560 × 1440).

## 5. Things to watch
- **Close the workbooks in Tableau** while the scheduled task runs; otherwise the extract is not updated, and the log says so.
- **Keep the file name** `Cyclistic_trajets_agreges.csv`: the workbook and scripts expect it.
- **Demo mode.** `MODE = "demo"` in the notebook regenerates simulated data offline, useful for testing without Internet.
- **Backups.** `actualiser_twbx.py` keeps the last 3 versions of each workbook in `Data Source\Sauvegardes`.
