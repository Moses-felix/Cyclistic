@echo off
rem ======================================================================
rem  Cron Tableau - mise a jour des donnees du projet "Cyclistic"
rem  1. execute le notebook Mise_a_jour_donnees_Cyclistic.ipynb avec le venv
rem     -> verifie s'il existe un nouveau mois Divvy, le telecharge, nettoie, agrege
rem     -> ecrit Cyclistic_trajets_agreges.csv + Cyclistic_qualite.csv (sauvegarde avant)
rem     -> ne fait rien s'il n'y a pas de nouveau mois
rem  2. met a jour l'extrait et le texte de periode DANS les classeurs .twbx (actualiser_twbx.py)
rem  3. copie "Data Source" dans OneDrive\Fichier_Tableau\<projet>\Data Source
rem     (Brut et Sauvegardes exclus)
rem  Journal : log_cyclistic.txt (dans ce dossier Code)
rem  Option  : --simulation  (calcule et controle sans rien ecrire)
rem  Code retour : 0 = OK, 1 = erreur notebook, 2 = erreur extrait, 3 = erreur copie OneDrive
rem ======================================================================
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"

rem ---- A ADAPTER -------------------------------------------------------
set "PYTHON=D:\A_PROJET\.venv\Scripts\python.exe"
set "DOSSIER_ONEDRIVE=Fichier_Tableau"
rem ----------------------------------------------------------------------

set "NOTEBOOK=Mise_a_jour_donnees_Cyclistic.ipynb"
set "DOSSIER_DONNEES=Data Source"
set "JOURNAL=%~dp0log_cyclistic.txt"

for %%I in ("%~dp0..") do set "PROJET_DIR=%%~fI"
for %%I in ("%PROJET_DIR%") do set "PROJET=%%~nxI"
set "DONNEES=%PROJET_DIR%\%DOSSIER_DONNEES%"
set "CLASSEUR=%PROJET_DIR%\Cyclistic_analyse_clients_FR.twbx"
set "CLASSEUR_PRES=%PROJET_DIR%\Cyclistic_analyse_clients_FR_presentation_1920x1080.twbx"
if not defined OneDrive set "OneDrive=%USERPROFILE%\OneDrive"
set "MIROIR=%OneDrive%\%DOSSIER_ONEDRIVE%\%PROJET%\%DOSSIER_DONNEES%"

rem 1. donnees
"%PYTHON%" run_notebook.py "%NOTEBOOK%" --set "DOSSIER_SOURCE=%DONNEES%" %* >> "%JOURNAL%" 2>&1
if errorlevel 1 (
    echo [ECHEC] notebook en erreur : suite annulee>> "%JOURNAL%"
    exit /b 1
)
echo %* | find /i "--simulation" >nul && (
    echo [SIMULATION] aucune ecriture : extrait et copie OneDrive ignores>> "%JOURNAL%"
    exit /b 0
)

rem 2. extrait des classeurs Tableau (web 1280x720 et presentation 1920x1080 ; rien si deja a jour)
"%PYTHON%" actualiser_twbx.py "%CLASSEUR%" "%DONNEES%\Cyclistic_trajets_agreges.csv" >> "%JOURNAL%" 2>&1
if errorlevel 1 set "CODE=2"
if exist "%CLASSEUR_PRES%" (
    "%PYTHON%" actualiser_twbx.py "%CLASSEUR_PRES%" "%DONNEES%\Cyclistic_trajets_agreges.csv" >> "%JOURNAL%" 2>&1
    if errorlevel 1 set "CODE=2"
)
if defined CODE (
    echo [ATTENTION] extrait non mis a jour : classeur ouvert ou erreur ^(voir ci-dessus^)>> "%JOURNAL%"
    set "CODE=2"
)

rem 3. copie OneDrive
robocopy "%DONNEES%" "%MIROIR%" /E /XD Sauvegardes Brut /R:2 /W:5 /NP /NJH /NDL /NFL >> "%JOURNAL%" 2>&1
if errorlevel 8 (
    echo [ECHEC] copie vers OneDrive : %MIROIR%>> "%JOURNAL%"
    exit /b 3
)
echo [OK] donnees copiees dans %MIROIR%>> "%JOURNAL%"
echo.>> "%JOURNAL%"
if defined CODE exit /b %CODE%
exit /b 0
