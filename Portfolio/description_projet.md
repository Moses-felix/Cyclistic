# Cyclistic : analyse des clients — Tableau

*English version: [project_description_EN.md](project_description_EN.md)*

## Texte court (carte du portfolio)
6,1 millions de trajets Divvy réels sur 12 mois glissants. Abonnés vs occasionnels : heures, jours, saisons, durées. Pipeline Python actualisé automatiquement.

## Texte long (page projet, Tableau Public, GitHub)
**Question métier.** Cyclistic, réseau de vélos partagés de Chicago (étude de cas du certificat Google Data Analytics), veut convertir ses usagers occasionnels en abonnés annuels. En quoi les deux publics utilisent-ils le service différemment ?

**Ce que j'ai fait.**
- **Reprise d'un dashboard existant** (design original : Jhermien Paul Alejandria) :
  - le classeur publié était inutilisable (extrait et images absents, échantillon de 4 jours) ;
  - je l'ai reconstruit sur les **vraies données Divvy** et traduit en français ;
  - j'ai corrigé les KPI, qui se vidaient dès qu'un filtre était appliqué (LOD + filtres de contexte).
- **Pipeline Python** :
  - téléchargement automatique des fichiers mensuels publics ;
  - nettoyage documenté (doublons, durées < 1 min ou > 24 h…) avec un rapport qualité par mois ;
  - agrégation de 6,1 M trajets en ~35 000 lignes, avec une durée moyenne pondérée ;
  - 11 contrôles bloquants.
- **Automatisation** : une tâche Windows quotidienne détecte les nouveaux mois, met à jour l'extrait du `.twbx` (Hyper API) et copie les données vers OneDrive. En option, GitHub Actions et Google Sheets prennent le relais pour une actualisation en ligne, PC éteint.
- **Documentation** : PDF en français et en anglais, dont les chiffres sont recalculés depuis les données à chaque génération.

**Enseignements (nov. 2025 – oct. 2026).**
- Les abonnés font 65 % des trajets. Ils roulent en semaine (mardi en tête), avec un pic le matin à 8 h et un autre à 17 h : un usage domicile-travail.
- Les occasionnels roulent surtout l'après-midi, et le samedi est leur jour le plus chargé. Le week-end pèse 38 % de leurs trajets, contre 24 % chez les abonnés.
- Leurs trajets durent 18,0 min en moyenne, contre 12,1 min pour les abonnés (× 1,5) : un usage de loisir.
- L'été concentre 40 % des trajets, l'hiver 8 %. Le vélo électrique assure 71 % des trajets.

**Outils.** Tableau Desktop Public Edition, Python (pandas, Tableau Hyper API, ReportLab), Planificateur de tâches Windows, OneDrive, GitHub Actions, Google Sheets.

## Questions d'entretien à préparer
1. Pourquoi agréger les données, et comment calculer une durée moyenne juste après agrégation ?
2. Pourquoi les KPI basés sur `{MAX(...)}` se vidaient-ils avec les filtres, et que change un filtre de contexte ?
3. Quelles règles de nettoyage avez-vous appliquées et pourquoi (< 1 min, > 24 h) ?
4. Quelles actions marketing recommandez-vous à partir de ces résultats ?
