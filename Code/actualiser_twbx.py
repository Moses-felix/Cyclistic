"""
Met à jour l'extrait de données DANS le classeur Tableau packagé (.twbx) à partir de
Data Source/Cyclistic_trajets_agreges.csv, sans ouvrir Tableau. Il reste à republier sur Tableau Public.

Usage :
  python actualiser_twbx.py "<classeur.twbx>" "<Cyclistic_trajets_agreges.csv>"

- Ne fait rien si le classeur est déjà plus récent que le CSV.
- Fermez le classeur dans Tableau avant de lancer le script.
- Une copie de l'ancien .twbx est gardée dans Data Source/Sauvegardes.
- Nécessite : pip install tableauhyperapi pandas
Code de sortie : 0 = OK ou déjà à jour, 1 = erreur.
"""
import datetime as dt
import math
import os
import shutil
import sys
import tempfile
import zipfile

import re

import pandas as pd
from tableauhyperapi import HyperProcess, Telemetry, Connection, Inserter


def conv(v, typ):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    s = str(typ)
    if s.startswith(("BIG_INT", "INT", "SMALL_INT")): return int(v)
    if s.startswith("DOUBLE"): return float(v)
    if s.startswith("DATE"): return pd.Timestamp(v).date()
    return str(v)


MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
MOTIF_PERIODE = re.compile(r"(Données Divvy \(Chicago\) :[^<]*|DONNÉES DE DÉMONSTRATION[^<]*)")


def texte_periode(df):
    """Texte affiché en bas à gauche du tableau de bord."""
    if str(df.source.iloc[0]) == "Démo":
        return "DONNÉES DE DÉMONSTRATION · lancez le notebook"
    d = pd.to_datetime(df.ride_date)
    return f"Données Divvy (Chicago) : {MOIS[d.min().month - 1]} {d.min().year} – {MOIS[d.max().month - 1]} {d.max().year}"


def texte_actuel(twbx):
    """Texte de période actuellement affiché dans le classeur (None s'il est introuvable)."""
    with zipfile.ZipFile(twbx) as z:
        for m in z.namelist():
            if m.endswith(".twb"):
                trouve = MOTIF_PERIODE.search(z.read(m).decode("utf-8"))
                if trouve:
                    return trouve.group(0)
    return None


def main(twbx, csv):
    df = pd.read_csv(csv)
    # Le classeur peut avoir été réenregistré dans Tableau après le CSV : on ne saute la mise à jour
    # que si le texte de période correspond aussi aux données.
    if os.path.getmtime(twbx) > os.path.getmtime(csv) and texte_actuel(twbx) in (texte_periode(df), None):
        print("[OK] classeur déjà à jour (plus récent que le CSV)")
        return
    tmpdir = tempfile.mkdtemp()
    with zipfile.ZipFile(twbx) as z:
        z.extractall(tmpdir); membres = z.namelist()
    maj = 0
    with HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU) as hp:
        for m in [m for m in membres if m.startswith("Data/") and m.lower().endswith((".hyper", ".tmp"))]:
            try:
                conn = Connection(hp.endpoint, os.path.join(tmpdir, m))
            except Exception:
                continue
            with conn as c:
                for schema in c.catalog.get_schema_names():
                    for t in c.catalog.get_table_names(schema):
                        d = c.catalog.get_table_definition(t)
                        cols = [x.name.unescaped for x in d.columns]
                        if not set(cols) <= set(df.columns):
                            continue
                        c.execute_command(f"DELETE FROM {t}")
                        with Inserter(c, d) as ins:
                            ins.add_rows([conv(r[n], x.type) for n, x in zip(cols, d.columns)]
                                         for r in df[cols].astype(object).to_dict("records"))
                            ins.execute()
                        print(f"[extrait] {t} <- {os.path.basename(csv)} ({len(df)} lignes)")
                        maj += 1
    if maj == 0:
        raise RuntimeError("Aucune table d'extrait compatible avec le CSV dans le classeur.")
    periode = texte_periode(df)
    for m in [m for m in membres if m.endswith(".twb")]:
        chemin = os.path.join(tmpdir, m)
        with open(chemin, encoding="utf-8") as f:
            xml = f.read()
        xml, n = MOTIF_PERIODE.subn(periode, xml)
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(xml)
        print(f"[texte] période : « {periode} »" + ("" if n else " (texte introuvable dans le classeur)"))
    sauvegardes = os.path.join(os.path.dirname(os.path.abspath(csv)), "Sauvegardes")
    os.makedirs(sauvegardes, exist_ok=True)
    base = os.path.splitext(os.path.basename(twbx))[0]
    shutil.copy2(twbx, os.path.join(sauvegardes, f"{base}_{dt.datetime.now():%Y%m%d_%H%M%S}.twbx"))
    for vieux in sorted(f for f in os.listdir(sauvegardes) if f.startswith(base + "_") and f.endswith(".twbx"))[:-3]:
        os.remove(os.path.join(sauvegardes, vieux))                   # 3 copies du classeur suffisent
    nouveau = twbx + ".nouveau"
    with zipfile.ZipFile(nouveau, "w", zipfile.ZIP_DEFLATED) as z:
        for m in membres:
            z.write(os.path.join(tmpdir, m), m)
    os.replace(nouveau, twbx)
    shutil.rmtree(tmpdir, ignore_errors=True)
    print(f"[OK] extrait mis à jour dans {twbx}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        main(sys.argv[1], sys.argv[2])
    except PermissionError:
        print("[ÉCHEC] Le classeur est ouvert dans Tableau : fermez-le puis relancez."); sys.exit(1)
    except Exception as e:
        print(f"[ÉCHEC] {e}"); sys.exit(1)
