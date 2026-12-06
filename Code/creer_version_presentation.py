"""
Crée Cyclistic_analyse_clients_FR_presentation_1920x1080.twbx à partir du classeur 1280 x 720.

Les zones d'un tableau de bord Tableau sont stockées en coordonnées relatives (0 à 100 000) :
il suffit de changer la taille fixe pour que la mise en page suive. Les polices, elles, sont en
points : elles sont multipliées par 1,5 (1920 / 1280) pour garder les mêmes proportions.

Usage (depuis Code) :
  python creer_version_presentation.py
  python creer_version_presentation.py "<source.twbx>" "<cible.twbx>"

À relancer après toute modification du classeur 1280 x 720 dans Tableau.
"""
import os
import re
import sys
import zipfile

ICI = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(ICI, "..", "Cyclistic_analyse_clients_FR.twbx")
CIBLE = os.path.join(ICI, "..", "Cyclistic_analyse_clients_FR_presentation_1920x1080.twbx")
L0, H0, L1, H1 = 1280, 720, 1920, 1080
FACTEUR = L1 / L0


def agrandir(m):
    return f"{m.group(1)}{max(1, round(int(m.group(2)) * FACTEUR))}{m.group(3)}"


def convertir(xml):
    ancienne = f"maxheight='{H0}' maxwidth='{L0}' minheight='{H0}' minwidth='{L0}'"
    if ancienne not in xml:
        raise RuntimeError(f"Taille {L0} x {H0} introuvable dans le classeur source.")
    xml = xml.replace(ancienne, f"maxheight='{H1}' maxwidth='{L1}' minheight='{H1}' minwidth='{L1}'")
    xml = re.sub(r"(fontsize=')(\d+)(')", agrandir, xml)
    xml = re.sub(r"(attr='font-size' value=')(\d+)(')", agrandir, xml)
    return xml


def main(source, cible):
    with zipfile.ZipFile(source) as zs, zipfile.ZipFile(cible + ".nouveau", "w", zipfile.ZIP_DEFLATED) as zc:
        for info in zs.infolist():
            data = zs.read(info)
            if info.filename.endswith(".twb"):
                data = convertir(data.decode("utf-8")).encode("utf-8")
                info = zipfile.ZipInfo(os.path.basename(cible)[:-1], info.date_time)  # .twbx -> .twb
            zc.writestr(info, data, zipfile.ZIP_DEFLATED)
    os.replace(cible + ".nouveau", cible)
    print(f"[OK] {os.path.basename(cible)} : {L1} x {H1}, polices x{FACTEUR:g}")


if __name__ == "__main__":
    if len(sys.argv) not in (1, 3):
        sys.exit(__doc__)
    try:
        main(*(sys.argv[1:] or (SOURCE, CIBLE)))
    except PermissionError:
        print("[ÉCHEC] Le classeur cible est ouvert dans Tableau : fermez-le puis relancez."); sys.exit(1)
    except Exception as e:
        print(f"[ÉCHEC] {e}"); sys.exit(1)
