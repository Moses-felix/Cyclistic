# Cyclistic — Analyse des clients (Tableau, en français)

*English version: [README2.md](README2.md)*

**Dashboard en ligne : [Tableau Public](https://public.tableau.com/views/Cyclistic_analyse_clients_FR/Analyseclients)**

**Question** : en quoi les abonnés annuels et les usagers occasionnels du vélo partagé utilisent-ils le service différemment ?

Ce tableau de bord Tableau s'appuie sur les **vraies données Divvy** de Chicago, sur les 12 derniers mois (actuellement nov. 2025 – oct. 2026 : 6,1 millions de trajets). Un pipeline Python télécharge, nettoie et agrège les trajets, puis une tâche planifiée met tout à jour : nouveau mois, classeurs `.twbx`, copie OneDrive.

> Design original : **Jhermien Paul Alejandria** (*Cyclistic Bike-Share Customer Dashboard*, étude de cas Google Data Analytics).
> Adaptation, traduction, pipeline de données, correction des KPI et automatisation : **Moise Hounmenou**.
> Données : Divvy / Lyft Bikes and Scooters, LLC, licence *Divvy Data License Agreement*.

## 1. Premier lancement (10 minutes)

Les classeurs sont livrés avec les données Divvy déjà chargées. En bas à gauche, le dashboard affiche « Données Divvy (Chicago) : … ». S'il affiche « DONNÉES DE DÉMONSTRATION », chargez les vraies données :

1. Installez les dépendances une fois. Dans un terminal ouvert dans `Code` :
   ```bat
   D:\A_PROJET\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. Ouvrez `Code\Mise_a_jour_donnees_Cyclistic.ipynb` et faites *Exécuter tout*. Le notebook télécharge 12 mois de données, soit environ 350 Mo de zips, supprimés après traitement. Comptez 3 à 6 minutes.
3. Mettez à jour les classeurs **sans Tableau**. Dans un terminal ouvert dans `Code`, avec Tableau fermé :
   ```bat
   python actualiser_twbx.py "..\Cyclistic_analyse_clients_FR.twbx" "..\Data Source\Cyclistic_trajets_agreges.csv"
   python actualiser_twbx.py "..\Cyclistic_analyse_clients_FR_presentation_1920x1080.twbx" "..\Data Source\Cyclistic_trajets_agreges.csv"
   ```
   Le script met à jour l'extrait et le texte de période. Il ne fait rien si le classeur est déjà à jour. Il agit aussi quand le classeur a été réenregistré dans Tableau après le CSV mais affiche encore une ancienne période.

   Autre méthode, **dans Tableau** : *Données → Trajets Divvy agrégés → Modifier la connexion* → `Data Source\Cyclistic_trajets_agreges.csv`, puis *Données → Actualiser*. Le texte de période n'est alors pas mis à jour.
4. Ouvrez **`Cyclistic_analyse_clients_FR.twbx`** dans Tableau Desktop **Public Edition**.
5. Faites les captures d'écran (voir `Ecrans/LISEZMOI.md`), puis régénérez la documentation PDF en français et en anglais :
   ```bat
   python Docs\construire_documentation.py
   ```

## 2. Contenu

```
Cyclistic_dashboard/
├── Cyclistic_analyse_clients_FR.twbx       ← classeur 1280 × 720 : à publier sur Tableau Public
├── Cyclistic_analyse_clients_FR_presentation_1920x1080.twbx  ← même classeur en plein écran Full HD
├── README.md · README2.md                  ← ce fichier (FR) et sa version anglaise
├── Code/
│   ├── Mise_a_jour_donnees_Cyclistic.ipynb ← nouveaux mois Divvy → nettoyage → agrégation → contrôles → écriture
│   ├── divvy.py                            ← téléchargement, nettoyage, agrégation, 11 contrôles, mode démo
│   ├── run_notebook.py                     ← exécute le notebook sans Jupyter (--set, --simulation)
│   ├── actualiser_twbx.py                  ← met à jour l'extrait et la période DANS le .twbx (Hyper API)
│   ├── creer_version_presentation.py       ← génère la version 1920 × 1080 à partir du classeur 1280 × 720
│   ├── cron_cyclistic.bat                  ← tâche quotidienne : notebook → .twbx → copie OneDrive
│   ├── installer_tache_planifiee.bat       ← crée la tâche Windows (tous les jours à 00:30)
│   └── requirements.txt
├── Data Source/
│   ├── Cyclistic_trajets_agreges.csv       ← table lue par Tableau
│   ├── Cyclistic_qualite.csv               ← lignes lues / écartées / conservées par mois
│   ├── Brut/                               ← cache par mois (exclu de OneDrive et de Git)
│   └── Sauvegardes/
├── Docs/
│   ├── Documentation_Cyclistic_FR.pdf · Documentation_Cyclistic_EN.pdf · construire_documentation.py
│   ├── dictionnaire_donnees.md · choix_et_corrections.md · guide_publication.md   (FR)
│   └── data_dictionary.md · design_choices_and_fixes.md · publishing_guide.md      (EN)
├── Ecrans/        ← vos captures (voir Ecrans/LISEZMOI.md)
├── Images/        ← photo, logo et fond du dashboard
├── Fonds/         ← PowerPoint du fond d'origine
├── Portfolio/     ← carte projet, code d'intégration, textes FR et EN
└── Automatisation/← GitHub Actions + Google Sheets (actualisation en ligne, PC éteint)
```

## 3. Mise à jour automatique (tâche planifiée)

1. Dans `Code\cron_cyclistic.bat`, adaptez la partie **A ADAPTER** :
   - `PYTHON` : chemin de votre venv ;
   - `DOSSIER_ONEDRIVE` : `Fichier_Tableau` par défaut.
2. Testez sans rien écrire : `cron_cyclistic.bat --simulation`, puis lisez `Code\log_cyclistic.txt`.
3. Double-cliquez sur `installer_tache_planifiee.bat` : la tâche « Tableau - Cyclistic » tournera chaque jour à 00:30.

Divvy publie un nouveau mois vers le 5 du mois suivant. Les autres jours, le notebook constate « Aucun nouveau mois : rien à faire » et s'arrête en quelques secondes.

Quand un mois arrive, la tâche enchaîne trois étapes :
- elle télécharge ce seul mois (les autres sont en cache) et retire le plus ancien ;
- elle met à jour les deux `.twbx` ;
- elle copie `Data Source` vers `%OneDrive%\Fichier_Tableau\Cyclistic_dashboard\Data Source`.

Il reste ensuite à republier sur Tableau Public (*Serveur → Tableau Public → Enregistrer*), et à relancer `Docs\construire_documentation.py` pour que les chiffres du PDF suivent. Pour supprimer la republication manuelle, voir l'option Google Sheets dans `Docs/guide_publication.md`.

## 4. Deux tailles de tableau de bord
- **1280 × 720** (`Cyclistic_analyse_clients_FR.twbx`) : la version à **publier sur Tableau Public**. Elle s'affiche entière sur un écran d'ordinateur portable.
- **1920 × 1080** (`…_presentation_1920x1080.twbx`) : la version pour le **mode présentation** (F7) sur un écran Full HD, en entretien ou en réunion. Elle remplit l'écran.

Un tableau de bord de taille fixe ne s'agrandit pas tout seul en mode présentation : d'où ces deux fichiers. La tâche planifiée met à jour les deux.

**Après une modification du classeur 1280 × 720 dans Tableau**, régénérez la version présentation :
```bat
python creer_version_presentation.py
```
Le script reprend le classeur 1280 × 720, passe la taille fixe à 1920 × 1080 et agrandit toutes les polices × 1,5. Les zones du dashboard étant stockées en coordonnées relatives, la mise en page suit. Ouvrez le résultat une fois dans Tableau pour vérifier qu'aucun texte n'est coupé.

Sur un écran d'une autre résolution, choisissez *Tableau de bord → Taille* et une taille fixe égale à la résolution de l'écran. Gardez le format 16:9 (par exemple 1600 × 900 ou 2560 × 1440).

## 5. Points d'attention
- **Fermez les classeurs dans Tableau** pendant la tâche planifiée : sinon l'extrait n'est pas mis à jour, et le journal l'indique.
- **Gardez le nom de fichier** `Cyclistic_trajets_agreges.csv` : le classeur et les scripts l'attendent.
- **Mode démo.** `MODE = "demo"` dans le notebook régénère des données simulées hors ligne, utile pour tester sans Internet.
- **Sauvegardes.** `actualiser_twbx.py` garde les 3 dernières versions de chaque classeur dans `Data Source\Sauvegardes`.
