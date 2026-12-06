# -*- coding: utf-8 -*-
"""
Données du tableau de bord Cyclistic : vrais trajets Divvy (Chicago), publiés chaque mois.

Chaîne de traitement :
  1. lister les fichiers mensuels disponibles sur https://divvy-tripdata.s3.amazonaws.com
  2. garder les NB_MOIS derniers mois (fenêtre glissante)
  3. pour chaque mois absent du cache : télécharger le zip, nettoyer, agréger, mettre en cache
  4. assembler la table agrégée + le rapport qualité, puis contrôler la cohérence

Agrégation : une ligne par (date, heure, type d'usager, type de vélo) avec le nombre de trajets
et la somme des minutes. Environ 5,5 millions de trajets par an deviennent ~45 000 lignes,
assez légères pour Tableau Public, Excel, Google Sheets et GitHub.

Règles de nettoyage (celles de l'étude de cas Google Data Analytics) :
  - doublons de ride_id supprimés
  - type d'usager ou type de vélo manquant : ligne supprimée
  - durée < 1 minute (faux départs, remises en station) ou > 24 h (vélos perdus ou volés) : supprimée
  - trajet commencé en dehors du mois du fichier : écarté (évite les doublons entre deux fichiers)

Données : Divvy / Lyft Bikes and Scooters, LLC, sous licence « Divvy Data License Agreement »
(https://divvybikes.com/data-license-agreement). Cyclistic est le nom fictif de l'étude de cas.
"""
from __future__ import annotations

import datetime as dt
import io
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

URL_BASE = "https://divvy-tripdata.s3.amazonaws.com"
MOTIF = re.compile(r"^(\d{6})-divvy-tripdata\.zip$")
MOIS_EN = ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"]
JOURS_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
COLONNES = ["ride_date", "year", "month_num", "month", "day", "hour", "member_casual",
            "rideable_type", "rides", "total_minutes", "source"]


# ------------------------------------------------------------------ 1. fichiers disponibles
def lister_mois(url_base: str = URL_BASE) -> list[str]:
    """Mois disponibles ('AAAAMM'), du plus ancien au plus récent."""
    if not url_base.startswith("http"):                       # dossier local (tests, miroir)
        noms = [p.name for p in Path(url_base).glob("*.zip")]
    else:
        noms, jeton = [], None
        while True:                                            # pagination S3 (1000 clés par page)
            url = f"{url_base}/?list-type=2" + (f"&continuation-token={urllib.request.quote(jeton)}" if jeton else "")
            with urllib.request.urlopen(url, timeout=60) as r:
                racine = ET.fromstring(r.read())
            ns = {"s3": racine.tag.split("}")[0].strip("{")}
            noms += [c.text for c in racine.findall("s3:Contents/s3:Key", ns)]
            if racine.findtext("s3:IsTruncated", default="false", namespaces=ns) != "true":
                break
            jeton = racine.findtext("s3:NextContinuationToken", namespaces=ns)
    return sorted(m.group(1) for n in noms if (m := MOTIF.match(n)))


def fenetre(mois_dispo: list[str], nb_mois: int) -> list[str]:
    """Les nb_mois derniers mois disponibles, qui doivent être consécutifs."""
    choisis = mois_dispo[-nb_mois:]
    attendus = pd.period_range(end=pd.Period(choisis[-1], "M"), periods=nb_mois, freq="M").strftime("%Y%m").tolist()
    manquants = sorted(set(attendus) - set(choisis))
    if manquants:
        raise ValueError(f"Mois absents de la source : {manquants}")
    return attendus


# ------------------------------------------------------------------ 2. un mois : téléchargement, nettoyage, agrégation
def telecharger(mois: str, dossier: Path, url_base: str = URL_BASE) -> Path:
    dossier.mkdir(parents=True, exist_ok=True)
    cible = dossier / f"{mois}-divvy-tripdata.zip"
    if cible.exists():
        return cible
    if not url_base.startswith("http"):
        cible.write_bytes((Path(url_base) / cible.name).read_bytes())
        return cible
    tmp = cible.with_suffix(".part")
    with urllib.request.urlopen(f"{url_base}/{cible.name}", timeout=300) as r, open(tmp, "wb") as f:
        while bloc := r.read(1 << 20):
            f.write(bloc)
    tmp.replace(cible)
    return cible


def lire_zip(chemin: Path) -> pd.DataFrame:
    with zipfile.ZipFile(chemin) as z:
        csvs = [n for n in z.namelist() if n.lower().endswith(".csv") and not n.startswith("__MACOSX")]
        morceaux = [pd.read_csv(z.open(n), usecols=["ride_id", "rideable_type", "started_at", "ended_at", "member_casual"],
                                dtype=str) for n in csvs]
    return pd.concat(morceaux, ignore_index=True)


def nettoyer_agreger(brut: pd.DataFrame, mois: str) -> tuple[pd.DataFrame, dict]:
    """Nettoie un mois de trajets et renvoie (table agrégée, statistiques de qualité)."""
    q = {"mois": mois, "lignes_lues": len(brut)}
    d = brut.drop_duplicates("ride_id")
    q["doublons"] = q["lignes_lues"] - len(d)
    d = d.dropna(subset=["member_casual", "rideable_type", "started_at", "ended_at"])
    q["valeurs_manquantes"] = q["lignes_lues"] - q["doublons"] - len(d)
    debut = pd.to_datetime(d.started_at.str.replace(" UTC", "", regex=False), format="mixed")
    fin = pd.to_datetime(d.ended_at.str.replace(" UTC", "", regex=False), format="mixed")
    minutes = (fin - debut).dt.total_seconds() / 60
    q["moins_1_min"] = int((minutes < 1).sum())
    q["plus_24_h"] = int((minutes > 1440).sum())
    garde = (minutes >= 1) & (minutes <= 1440)
    dans_mois = debut.dt.strftime("%Y%m") == mois                 # trajet commencé dans le mois du fichier
    q["hors_mois"] = int((garde & ~dans_mois).sum())
    garde &= dans_mois
    d = d.loc[garde].assign(debut=debut[garde], minutes=minutes[garde])
    q["trajets_conserves"] = len(d)
    agg = (d.assign(ride_date=d.debut.dt.date, hour=d.debut.dt.hour)
             .groupby(["ride_date", "hour", "member_casual", "rideable_type"], as_index=False)
             .agg(rides=("ride_id", "size"), total_minutes=("minutes", "sum")))
    return completer_colonnes(agg, "Divvy"), q


def completer_colonnes(agg: pd.DataFrame, source: str) -> pd.DataFrame:
    jour = pd.to_datetime(agg.ride_date)
    agg = agg.assign(year=jour.dt.year, month_num=jour.dt.month,
                     month=[MOIS_EN[m - 1] for m in jour.dt.month], day=[JOURS_EN[w] for w in jour.dt.weekday],
                     total_minutes=agg.total_minutes.round(2), source=source)
    agg["ride_date"] = jour.dt.date
    for c in ("year", "month_num", "hour", "rides"):
        agg[c] = agg[c].astype("int64")
    return agg[COLONNES]


def traiter_mois(mois: str, dossier_brut: Path, url_base: str = URL_BASE, garder_zip: bool = False):
    """Renvoie (agrégat, qualité) d'un mois, depuis le cache s'il existe."""
    cache_a, cache_q = dossier_brut / f"agrege_{mois}.csv", dossier_brut / f"qualite_{mois}.csv"
    if cache_a.exists() and cache_q.exists():
        a = pd.read_csv(cache_a, parse_dates=["ride_date"])
        return completer_colonnes(a.drop(columns=["source"]), a.source.iloc[0]), pd.read_csv(cache_q).iloc[0].to_dict()
    zp = telecharger(mois, dossier_brut, url_base)
    a, q = nettoyer_agreger(lire_zip(zp), mois)
    a.to_csv(cache_a, index=False)
    pd.DataFrame([q]).to_csv(cache_q, index=False)
    if not garder_zip:
        zp.unlink()
    return a, q


def construire(nb_mois: int, dossier_brut: Path, url_base: str = URL_BASE, garder_zip: bool = False, journal=print):
    """Table agrégée et rapport qualité des nb_mois derniers mois disponibles."""
    mois = fenetre(lister_mois(url_base), nb_mois)
    journal(f"Fenêtre : {mois[0]} → {mois[-1]} ({len(mois)} mois)")
    parties, qualite = [], []
    for m in mois:
        deja = (dossier_brut / f"agrege_{m}.csv").exists()
        a, q = traiter_mois(m, dossier_brut, url_base, garder_zip)
        journal(f"  {m} : {int(q['trajets_conserves']):>9,} trajets conservés sur {int(q['lignes_lues']):>9,}"
                f"{'  (cache)' if deja else '  (téléchargé)'}".replace(",", " "))
        parties.append(a); qualite.append(q)
    table = pd.concat(parties, ignore_index=True).sort_values(["ride_date", "hour", "member_casual", "rideable_type"])
    return table.reset_index(drop=True), pd.DataFrame(qualite), mois


def nettoyer_cache(dossier_brut: Path, mois_gardes: list[str]) -> int:
    """Supprime les fichiers de cache des mois sortis de la fenêtre."""
    n = 0
    for p in dossier_brut.glob("*_??????.csv"):
        if p.stem[-6:] not in mois_gardes:
            p.unlink(); n += 1
    return n


# ------------------------------------------------------------------ 3. contrôles
def controles(table: pd.DataFrame, qualite: pd.DataFrame, mois: list[str], afficher=True) -> bool:
    t = table
    periode = pd.to_datetime(t.ride_date).dt.strftime("%Y%m")
    duree = t.total_minutes / t.rides
    regles = {
        "Colonnes attendues": list(t.columns) == COLONNES,
        "Tous les mois de la fenêtre présents": sorted(periode.unique()) == sorted(mois),
        "Aucun trajet hors fenêtre": periode.isin(mois).all(),
        "Une ligne par date, heure, usager et vélo": not t.duplicated(["ride_date", "hour", "member_casual", "rideable_type"]).any(),
        "Heures entre 0 et 23": t.hour.between(0, 23).all(),
        "Types d'usager connus (member, casual)": t.member_casual.isin(["member", "casual"]).all(),
        "Nombre de trajets strictement positif": (t.rides > 0).all(),
        "Durée moyenne entre 1 min et 24 h": duree.between(1, 1440).all(),
        "Mois et jour cohérents avec la date": (t.month == [MOIS_EN[d.month - 1] for d in pd.to_datetime(t.ride_date)]).all()
                                               and (t.day == [JOURS_EN[d.weekday()] for d in pd.to_datetime(t.ride_date)]).all(),
        "Total = trajets conservés du rapport qualité": int(t.rides.sum()) == int(qualite.trajets_conserves.sum()),
        "Les deux types d'usager présents chaque mois": (t.groupby(periode).member_casual.nunique() == 2).all(),
    }
    if afficher:
        for nom, ok in regles.items():
            print(("OK    " if ok else "ÉCHEC "), nom)
    if not all(regles.values()):
        raise ValueError("Données incohérentes : " + ", ".join(k for k, v in regles.items() if not v))
    return True


# ------------------------------------------------------------------ 4. données de démonstration (sans Internet)
def donnees_demo(fin: dt.date | None = None, nb_mois: int = 12, graine: int = 7):
    """Données simulées au même format, calées sur les tendances connues de Divvy.
    Servent seulement à livrer un classeur qui s'ouvre ; la colonne source vaut « Démo »."""
    rng = np.random.default_rng(graine)
    fin = pd.Period(fin or (dt.date.today().replace(day=1) - dt.timedelta(days=1)), "M")
    mois = pd.period_range(end=fin, periods=nb_mois, freq="M")
    saison = {1: .30, 2: .32, 3: .55, 4: .80, 5: 1.15, 6: 1.45, 7: 1.60, 8: 1.55, 9: 1.35, 10: 1.05, 11: .60, 12: .35}
    h = np.arange(24)
    profil = {
        "member": lambda wk: (np.exp(-((h - 8) ** 2) / 2.5) * 1.6 + np.exp(-((h - 17) ** 2) / 3.5) * 2.2 + .35 *
                              np.exp(-((h - 13) ** 2) / 18)) if wk else np.exp(-((h - 14) ** 2) / 14) * 1.5 + .03,
        "casual": lambda wk: (np.exp(-((h - 17) ** 2) / 6) * 1.4 + .5 * np.exp(-((h - 13) ** 2) / 14)) if wk
                              else np.exp(-((h - 14) ** 2) / 12) * 2.3 + .03,
    }
    base_jour = {"member": 9200, "casual": 6100}
    duree = {"member": 12.5, "casual": 21.0}
    velo = {"electric_bike": .58, "classic_bike": .42}
    lignes, qualite = [], []
    for p in mois:
        kept = 0
        for jour in pd.date_range(p.start_time, p.end_time, freq="D"):
            wk = jour.weekday() < 5
            for u in ("member", "casual"):
                facteur = saison[jour.month] * (1.0 if wk else (0.78 if u == "member" else 1.45))
                pr = profil[u](wk); pr = pr / pr.sum()
                total = rng.poisson(base_jour[u] * facteur * rng.uniform(.85, 1.15))
                for hh, n_h in enumerate(rng.multinomial(total, pr)):
                    for v, part in velo.items():
                        n = int(rng.binomial(n_h, part))
                        if n == 0:
                            continue
                        moy = duree[u] * (1.25 if not wk else 1.0) * (0.85 if v == "electric_bike" else 1.1) \
                              * (1.15 if 10 <= hh <= 18 else 0.9) * (0.8 + 0.4 * saison[jour.month] / 1.6)
                        lignes.append((jour.date(), hh, u, v, n, round(n * moy * rng.uniform(.9, 1.1), 2)))
                        kept += n
        qualite.append({"mois": p.strftime("%Y%m"), "lignes_lues": 0, "doublons": 0, "valeurs_manquantes": 0,
                        "moins_1_min": 0, "plus_24_h": 0, "hors_mois": 0, "trajets_conserves": kept})
    t = pd.DataFrame(lignes, columns=["ride_date", "hour", "member_casual", "rideable_type", "rides", "total_minutes"])
    return completer_colonnes(t, "Démo"), pd.DataFrame(qualite), [p.strftime("%Y%m") for p in mois]
