# Choix et corrections par rapport au projet d'origine

*English version: [design_choices_and_fixes.md](design_choices_and_fixes.md)*

Projet d'origine : *Cyclistic Bike-Share Customer Dashboard*, de Jhermien Paul Alejandria. C'est l'étude de cas du certificat Google Data Analytics, sur les données 2022.

## Problèmes constatés dans le projet d'origine
| Constat | Conséquence |
|---|---|
| Le `.twbx` ne contient ni l'extrait de données, ni les images | le classeur s'ouvre vide et sans fond |
| `Data Source.zip` ne contient que 100 000 trajets sur 4 jours de juillet 2022 | impossible de reproduire le dashboard (5,54 M trajets) |
| Données figées sur 2022 | aucune mise à jour possible |
| Les KPI « le plus actif / le plus chargé » comparent un `INCLUDE` filtré à un `{MAX(...)}` calculé **avant** les filtres | dès qu'on filtre (mois, jour, vélo…), les KPI peuvent rester vides |
| Infobulle « heure (UTC-5) » | les heures Divvy sont en heure locale de Chicago (UTC-6 l'hiver, UTC-5 l'été) |
| Classeur en anglais | — |

## Ce qui a été fait
1. **Vraies données, à jour** : téléchargement des fichiers mensuels Divvy et fenêtre glissante des 12 derniers mois. Le notebook ne télécharge que les mois nouveaux, grâce au cache.
2. **Nettoyage documenté** : doublons, valeurs manquantes, durées < 1 min ou > 24 h, départs hors du mois du fichier. Un rapport qualité est produit pour chaque mois.
3. **Agrégation** : ~6 M trajets ramenés à ~35 000 lignes (date × heure × usager × vélo). Le classeur reste léger pour Tableau Public, GitHub (< 100 Mo) et Google Sheets.
4. **Calculs adaptés** :
   - nombre de trajets : `COUNT([ride_id])` devient `SUM([rides])` ;
   - durée moyenne : `AVG([duration_mins])` devient `SUM([total_minutes]) / SUM([rides])`, une moyenne pondérée.
5. **KPI fiables avec les filtres** : les filtres (type d'usager, vélo, mois, jour, heure) passent en *filtres de contexte*. Ils s'appliquent ainsi avant les expressions LOD `{MAX(...)}`.
6. **Français** :
   - titres, infobulles, filtres et textes traduits ;
   - mois, jours, types d'usager et de vélo traduits par des alias ;
   - saisons renommées (Printemps, Été, Automne, Hiver) ;
   - KPI affichés en français.
7. **Période à jour** : le texte « Data from Cyclistic (January to December 2022) » est réécrit par `actualiser_twbx.py` à chaque mise à jour, par exemple « Données Divvy (Chicago) : nov. 2025 – oct. 2026 ». Les données de démonstration sont signalées par un avertissement.
8. **Libellés courts** pour tenir dans les graphiques : mois en abrégé (Jan, Fév…), types de vélo « Électrique » et « Classique ».
9. **Deux tailles** : 1280 × 720 pour le web, 1920 × 1080 pour le mode présentation. La seconde est générée par `creer_version_presentation.py`, qui agrandit les polices × 1,5.
10. **Images restaurées** : le fond a été rendu à partir du PowerPoint d'origine, le logo extrait du même fichier.
11. **Crédits** : « Adapté par Moise Hounmenou », avec la photo, et « Design original : Jhermien Paul Alejandria ».
12. Feuilles masquées et tableau de bord renommé « Analyse clients ».

## Ajouts de décembre 2026
13. **Vraies données chargées** : les classeurs livrés contiennent désormais les données Divvy de nov. 2025 à oct. 2026 (6 129 092 trajets, 34 520 lignes agrégées), et non plus les données de démonstration.
14. **Mise à jour plus sûre** : `actualiser_twbx.py` s'arrêtait dès que le classeur était plus récent que le CSV, même si le texte de période indiquait encore « DONNÉES DE DÉMONSTRATION » (cas d'un classeur réenregistré dans Tableau). Il vérifie maintenant aussi ce texte.
15. **Version présentation reproductible** : le classeur 1920 × 1080 manquait. Il est maintenant généré par `Code/creer_version_presentation.py` à partir du classeur 1280 × 720 : taille fixe changée, mise en page conservée (coordonnées relatives), polices × 1,5.
16. **Documentation bilingue** : `construire_documentation.py` produit un PDF français et un PDF anglais. Les chiffres cités (parts, durées, pics horaires, jour le plus chargé, saisonnalité) sont recalculés depuis les données à chaque exécution : le texte reste juste après chaque nouveau mois.
17. **Constats corrigés** : sur les vraies données, les trajets des occasionnels durent 1,5 fois ceux des abonnés (18,0 min contre 12,1 min), et non « presque deux fois ». Les deux publics ont leur pic à 17 h ; seuls les abonnés ont aussi un pic le matin (8 h).
18. **Documentation en anglais** : `README2.md`, `Docs/data_dictionary.md`, `Docs/design_choices_and_fixes.md`, `Docs/publishing_guide.md` et `Portfolio/project_description_EN.md`.

## Limites
- **Délai de publication.** Divvy publie chaque mois avec environ 5 jours de décalage : les données ont toujours au moins un mois de retard.
- **Données de démonstration.** Le mode démo du notebook (`MODE = "demo"`) produit des données simulées, signalées en bas à gauche du dashboard. Le mode normal, qui demande Internet et environ 350 Mo de téléchargement temporaire, les remplace par les vraies données.
- **Version présentation.** La mise en page 1920 × 1080 est obtenue par mise à l'échelle : vérifiez-la une fois dans Tableau après chaque régénération.
- **Captures.** Le dashboard est en français : la documentation anglaise utilise les mêmes captures et traduit les libellés dans le texte.
- **Saisons.** Elles sont calculées pour l'hémisphère nord, par mois entiers.
