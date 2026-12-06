@echo off
rem ======================================================================
rem  Cree (ou remplace) la tache planifiee Windows qui lance cron_cyclistic.bat
rem  chaque jour a 00:30. Divvy publie un nouveau mois vers le 5 du mois suivant :
rem  les autres jours, le notebook constate qu'il n'y a rien de nouveau et s'arrete.
rem  Supprimer : schtasks /Delete /TN "Tableau - Cyclistic" /F
rem  Lancer maintenant : schtasks /Run /TN "Tableau - Cyclistic"
rem ======================================================================
setlocal
set "TACHE=Tableau - Cyclistic"
set "SCRIPT=%~dp0cron_cyclistic.bat"
schtasks /Create /TN "%TACHE%" /TR "\"%SCRIPT%\"" /SC DAILY /ST 08:00 /F
if errorlevel 1 (
    echo Echec de la creation de la tache.
) else (
    echo Tache "%TACHE%" creee : tous les jours a 08:00.
    echo Journal : %~dp0log_cyclistic.txt
)
pause
