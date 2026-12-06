# -*- coding: utf-8 -*-
"""
Construit la documentation PDF en français et en anglais :
    Docs/Documentation_Cyclistic_FR.pdf
    Docs/Documentation_Cyclistic_EN.pdf

Les captures d'écran sont lues dans le dossier Ecrans du projet :
    00_couverture.png (facultatif), 01_analyse_clients.png, 02_filtre_occasionnels.png, 03_filtre_week_end.png
Une capture absente est remplacée par un cadre « capture à ajouter ».
Les chiffres cités (trajets, parts, durées, pics) sont recalculés à partir de
Data Source/Cyclistic_trajets_agreges.csv à chaque exécution.

Relancez le script après avoir ajouté ou mis à jour vos captures :
    python Docs/construire_documentation.py           (FR + EN)
    python Docs/construire_documentation.py fr        (une seule langue)
Nécessite : pip install reportlab pillow pandas numpy
"""
import datetime as dt
import os
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image as RLImage, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

ICI = Path(__file__).resolve().parent
PROJET = ICI.parent
ECRANS, IMAGES = PROJET / "Ecrans", PROJET / "Images"
AUTEUR = "Moise HOUNMENOU"
ROLE = {"fr": "Data Analyst Business Intelligence", "en": "Business Intelligence Data Analyst"}
TMP = Path(tempfile.mkdtemp())

# ------------------------------------------------------------------ polices (Windows, puis Linux)
CANDIDATS = [("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf"),
             ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
             ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]
for reg, bold in CANDIDATS:
    if os.path.exists(reg) and os.path.exists(bold):
        pdfmetrics.registerFont(TTFont("Texte", reg)); pdfmetrics.registerFont(TTFont("Texte-Gras", bold))
        FONTE_PIL = bold
        break
else:
    sys.exit("Aucune police TrueType trouvée (Segoe UI, Arial ou DejaVu Sans).")

ENCRE, GRIS, BLEU = colors.HexColor("#1F1F24"), colors.HexColor("#6B6B76"), colors.HexColor("#1E63E9")
S = {
    "titre": ParagraphStyle("titre", fontName="Texte-Gras", fontSize=21, leading=26, textColor=ENCRE, spaceAfter=8),
    "h1": ParagraphStyle("h1", fontName="Texte-Gras", fontSize=14, leading=18, textColor=ENCRE, spaceBefore=10, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Texte-Gras", fontSize=11.5, leading=15, textColor=ENCRE, spaceBefore=6, spaceAfter=3),
    "corps": ParagraphStyle("corps", fontName="Texte", fontSize=10, leading=14.5, textColor=ENCRE, spaceAfter=6),
    "legende": ParagraphStyle("legende", fontName="Texte", fontSize=7.5, leading=10, textColor=GRIS, alignment=TA_CENTER, spaceAfter=8),
    "petit": ParagraphStyle("petit", fontName="Texte", fontSize=8, leading=11, textColor=GRIS),
    "cell": ParagraphStyle("cell", fontName="Texte", fontSize=8.5, leading=11.5, textColor=ENCRE),
    "cellg": ParagraphStyle("cellg", fontName="Texte-Gras", fontSize=8.5, leading=11.5, textColor=ENCRE),
}
LARGEUR = A4[0] - 40 * mm

JOURS = {"fr": dict(Monday="lundi", Tuesday="mardi", Wednesday="mercredi", Thursday="jeudi", Friday="vendredi",
                    Saturday="samedi", Sunday="dimanche"),
         "en": {j: j for j in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}}
MOIS = {"fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
               "novembre", "décembre"],
        "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]}


# ------------------------------------------------------------------ mise en forme des nombres
def nb(x, lang):
    return f"{x:,.0f}".replace(",", " " if lang == "fr" else ",")


def dec(x, lang):
    return f"{x:.1f}".replace(".", "," if lang == "fr" else ".")


def pct(x, lang):
    return f"{x * 100:.0f}" + (" %" if lang == "fr" else "%")


def heure(h, lang):
    if lang == "fr":
        return f"{h} h"
    return f"{h % 12 or 12} {'am' if h < 12 else 'pm'}"


def date(d, lang):
    return f"{d:%d/%m/%Y}" if lang == "fr" else f"{d:%B} {d.day}, {d.year}"


# ------------------------------------------------------------------ éléments graphiques
def degrade(l, h):
    """Fond dégradé bleu canard -> jaune (couleurs Cyclistic)."""
    import numpy as np
    a, b = np.array([28, 122, 135]), np.array([233, 214, 98])
    t = (np.linspace(0, 1, l)[None, :] + np.linspace(0, 1, h)[:, None]) / 2
    return Image.fromarray((a + (b - a) * t[..., None]).astype("uint8"), "RGB")


def capture(nom, legende, titre_vide, lang):
    """Capture posée sur un fond dégradé, ou cadre « à ajouter »."""
    l, h = 1600, 980
    fond = degrade(l, h)
    chemin = ECRANS / nom
    if chemin.exists():
        cap = Image.open(chemin).convert("RGB")
        cap.thumbnail((l - 140, h - 120))
        masque = Image.new("L", cap.size, 0)
        ImageDraw.Draw(masque).rounded_rectangle((0, 0, *cap.size), 18, fill=255)
        ombre = Image.new("RGBA", (cap.width + 30, cap.height + 30), (0, 0, 0, 0))
        ImageDraw.Draw(ombre).rounded_rectangle((15, 20, cap.width + 15, cap.height + 25), 22, fill=(40, 30, 90, 70))
        x, y = (l - cap.width) // 2, (h - cap.height) // 2
        fond.paste(ombre, (x - 15, y - 15), ombre)
        fond.paste(cap, (x, y), masque)
    else:
        l1, l2 = (("Capture à ajouter : ", "puis relancez Docs/construire_documentation.py") if lang == "fr" else
                  ("Screenshot to add: ", "then run Docs/construire_documentation.py again"))
        d = ImageDraw.Draw(fond)
        d.rounded_rectangle((90, 70, l - 90, h - 70), 26, fill=(255, 255, 255), outline=(150, 140, 210), width=4)
        f1, f2 = ImageFont.truetype(FONTE_PIL, 46), ImageFont.truetype(FONTE_PIL, 30)
        d.text((l // 2, h // 2 - 40), titre_vide, font=f1, fill=(60, 60, 80), anchor="mm")
        d.text((l // 2, h // 2 + 30), f"{l1}Ecrans/{nom}", font=f2, fill=(120, 120, 140), anchor="mm")
        d.text((l // 2, h // 2 + 75), l2, font=f2, fill=(120, 120, 140), anchor="mm")
    p = TMP / f"cadre_{lang}_{nom}"
    fond.save(p)
    return [RLImage(str(p), width=LARGEUR, height=LARGEUR * h / l), Paragraph(legende, S["legende"])]


def auteur(lang):
    photo = IMAGES / "photo_auteur.png"
    cell_photo = RLImage(str(photo), width=11 * mm, height=11 * mm * 512 / 470) if photo.exists() else ""
    texte = Paragraph(f"<font name='Texte-Gras'>{AUTEUR}</font><br/><font color='#6B6B76' size='8'>{ROLE[lang]}</font>", S["corps"])
    t = Table([[cell_photo, texte]], colWidths=[14 * mm, LARGEUR - 14 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def tableau(lignes, largeurs):
    data = [[Paragraph(c, S["cellg"] if i == 0 else S["cell"]) for c in l] for i, l in enumerate(lignes)]
    t = Table(data, colWidths=[LARGEUR * w for w in largeurs], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E3F1F2")),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9E0E3")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


def separateur():
    t = Table([[""]], colWidths=[LARGEUR], rowHeights=[2])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.HexColor("#C9E0E3"))]))
    return t


def pied_de_page(texte):
    def pied(c, doc):
        c.saveState(); c.setFont("Texte", 7.5); c.setFillColor(GRIS)
        c.drawString(20 * mm, 12 * mm, texte)
        c.drawRightString(A4[0] - 20 * mm, 12 * mm, f"{doc.page}")
        c.restoreState()
    return pied


# ------------------------------------------------------------------ chiffres calculés sur les données
def chiffres():
    """Chiffres lus dans les données agrégées (None si elles sont absentes)."""
    try:
        import pandas as pd
        t = pd.read_csv(PROJET / "Data Source" / "Cyclistic_trajets_agreges.csv")
    except Exception:
        return None
    d = pd.to_datetime(t.ride_date)
    par = t.groupby("member_casual").agg(r=("rides", "sum"), m=("total_minutes", "sum"))
    heure = t.pivot_table(index="hour", columns="member_casual", values="rides", aggfunc="sum")
    heure = heure / heure.sum()
    jour = t.pivot_table(index="day", columns="member_casual", values="rides", aggfunc="sum")
    jour = jour / jour.sum()
    mois = t.groupby("month_num").rides.sum()
    we = t[t.day.isin(["Saturday", "Sunday"])].groupby("member_casual").agg(r=("rides", "sum"), m=("total_minutes", "sum"))
    velo = t.groupby("rideable_type").rides.sum()
    ete, hiver = mois[mois.index.isin([6, 7, 8])].sum(), mois[mois.index.isin([12, 1, 2])].sum()
    return dict(
        total=int(t.rides.sum()), lignes=len(t), debut=d.min(), fin=d.max(), source=str(t.source.iloc[0]),
        part_ab=par.r["member"] / par.r.sum(),
        duree_ab=par.m["member"] / par.r["member"], duree_occ=par.m["casual"] / par.r["casual"],
        pic_ab=int(heure["member"].idxmax()), pic_occ=int(heure["casual"].idxmax()),
        matin_ab=heure.loc[8, "member"], matin_occ=heure.loc[8, "casual"],
        jour_ab=jour["member"].idxmax(), jour_occ=jour["casual"].idxmax(),
        we_ab=jour.loc[["Saturday", "Sunday"], "member"].sum(), we_occ=jour.loc[["Saturday", "Sunday"], "casual"].sum(),
        we_duree_ab=we.m["member"] / we.r["member"], we_duree_occ=we.m["casual"] / we.r["casual"],
        mois_max=int(mois.idxmax()), part_ete=ete / mois.sum(), part_hiver=hiver / mois.sum(),
        part_elec=velo.get("electric_bike", 0) / velo.sum())


# ------------------------------------------------------------------ textes FR / EN
def textes(lang, c):
    """Tous les textes du PDF, avec les chiffres insérés dans la langue voulue."""
    f = dict(nb=lambda x: nb(x, lang), dec=lambda x: dec(x, lang), pct=lambda x: pct(x, lang))
    if c:
        J, M = JOURS[lang], MOIS[lang]
        v = dict(total=f["nb"](c["total"]), lignes=f["nb"](c["lignes"]), debut=date(c["debut"], lang),
                 fin=date(c["fin"], lang), part_ab=f["pct"](c["part_ab"]), part_occ=f["pct"](1 - c["part_ab"]),
                 duree_ab=f["dec"](c["duree_ab"]), duree_occ=f["dec"](c["duree_occ"]),
                 ratio=f["dec"](c["duree_occ"] / c["duree_ab"]), pic_ab=heure(c["pic_ab"], lang), pic_occ=heure(c["pic_occ"], lang),
                 matin_ab=f["pct"](c["matin_ab"]), matin_occ=f["pct"](c["matin_occ"]),
                 jour_ab=J[c["jour_ab"]], jour_occ=J[c["jour_occ"]],
                 we_ab=f["pct"](c["we_ab"]), we_occ=f["pct"](c["we_occ"]),
                 we_duree_ab=f["dec"](c["we_duree_ab"]), we_duree_occ=f["dec"](c["we_duree_occ"]),
                 mois_max=M[c["mois_max"] - 1], part_ete=f["pct"](c["part_ete"]), part_hiver=f["pct"](c["part_hiver"]),
                 part_elec=f["pct"](c["part_elec"]))
    else:
        v = None

    if lang == "fr":
        T = dict(
            pied="Cyclistic · analyse des clients · Tableau · documentation",
            titre_pdf="Cyclistic — Analyse des clients — Documentation",
            couverture=("Réalisé avec Tableau", "Cyclistic · analyse des clients"),
            titre="Cyclistic : en quoi les abonnés et les usagers occasionnels utilisent-ils le vélo partagé différemment ?",
            intro="Cyclistic est le service de vélos en libre-service de Chicago imaginé dans l'étude de cas du certificat "
                  "Google Data Analytics. La direction veut convertir des usagers occasionnels en abonnés annuels : il faut "
                  "d'abord comprendre comment les deux publics roulent. Ce tableau de bord Tableau compare leurs trajets par "
                  "heure, jour, mois et type de vélo, sur les vraies données Divvy des douze derniers mois, actualisées "
                  "automatiquement.",
            demo="Ce PDF a été généré avec les données de démonstration. Relancez-le après le premier chargement des "
                 "données Divvy.",
            resume="Période : {debut} – {fin} · {total} trajets · {part_ab} effectués par des abonnés · durée moyenne "
                   "{duree_ab} min (abonnés) contre {duree_occ} min (occasionnels).",
            h_lire="Lire le tableau de bord",
            lire="L'en-tête affiche cinq indicateurs : l'usager le plus actif, le vélo le plus utilisé, l'heure de pointe, "
                 "le jour et le mois les plus chargés. À gauche, les filtres (type d'usager, type de vélo, heure, jour, mois) "
                 "agissent sur tout le tableau de bord, indicateurs compris. Le centre compare le volume de trajets, la "
                 "droite leur durée. En bas à gauche, la période des données est rappelée.",
            h_vue="Vue d'ensemble", cap1=("Tableau de bord Analyse clients", "Analyse clients"),
            vue="L'anneau donne la répartition des trajets : {part_ab} pour les abonnés, {part_occ} pour les occasionnels. "
                "Le vélo électrique domine ({part_elec} des trajets). Les courbes horaires montrent deux usages distincts : "
                "les abonnés ont un pic le matin (8 h : {matin_ab} de leurs trajets, contre {matin_occ} pour les "
                "occasionnels) et un second, plus fort, à {pic_ab} ; les occasionnels montent régulièrement au fil de "
                "l'après-midi jusqu'à {pic_occ}. L'été concentre {part_ete} des trajets et l'hiver seulement "
                "{part_hiver} : le mois le plus chargé est {mois_max}.",
            h_occ="Zoom sur les occasionnels", cap2=("Filtre : occasionnels", "Filtre occasionnels"),
            occ="Filtrés sur les seuls occasionnels, les indicateurs se recalculent : le jour le plus chargé devient le "
                "{jour_occ} (contre le {jour_ab} pour les abonnés). Le samedi et le dimanche représentent {we_occ} de leurs "
                "trajets, contre {we_ab} chez les abonnés. Leurs trajets durent en moyenne {duree_occ} min, soit {ratio} "
                "fois ceux des abonnés : c'est la marque d'un usage de loisir.",
            h_we="Le week-end", cap3=("Filtre : samedi et dimanche", "Filtre week-end"),
            we="Le week-end, l'écart de volume entre les deux publics se resserre et l'écart de durée se creuse : "
               "{we_duree_occ} min en moyenne pour les occasionnels contre {we_duree_ab} min pour les abonnés. C'est le "
               "moment le plus favorable pour une campagne de conversion vers l'abonnement.",
            h_reco="Recommandations",
            reco=[["Constat", "Action proposée"],
                  ["Les occasionnels roulent davantage le week-end et l'après-midi que les abonnés", "Offre d'abonnement « week-end » ou saisonnière, mise en avant en station le samedi"],
                  ["Leurs trajets sont plus longs", "Montrer l'économie réalisée avec l'abonnement sur les trajets longs (simulateur dans l'appli)"],
                  ["Forte saisonnalité (printemps–été)", "Lancer les campagnes en avril–mai, avant le pic d'été"],
                  ["Les abonnés font des trajets courts aux heures de bureau", "Cibler les occasionnels qui roulent déjà en semaine aux heures de pointe : ce sont les plus proches de l'abonnement"]],
            h_donnees="Données et mise à jour",
            donnees="Le notebook <b>Code/Mise_a_jour_donnees_Cyclistic.ipynb</b> télécharge les fichiers mensuels publiés "
                    "par Divvy, les nettoie (doublons, valeurs manquantes, durées de moins d'une minute ou de plus de 24 "
                    "heures, départs hors du mois du fichier), puis agrège les trajets par date, heure, type d'usager et "
                    "type de vélo. Onze contrôles bloquent l'écriture en cas d'incohérence, et un rapport qualité détaille "
                    "les lignes écartées chaque mois.",
            etapes=[["Étape", "Outil", "Rôle"],
                    ["1. Planification", "Planificateur de tâches Windows", "lance <b>cron_cyclistic.bat</b> chaque jour à 00:30"],
                    ["2. Données", "run_notebook.py + notebook", "détecte un nouveau mois Divvy ; sinon s'arrête sans rien écrire"],
                    ["3. Classeurs", "actualiser_twbx.py (Hyper API)", "met à jour l'extrait et le texte de période dans les deux .twbx, sans ouvrir Tableau"],
                    ["4. Copie", "robocopy", "copie Data Source dans OneDrive\\Fichier_Tableau\\&lt;projet&gt;"],
                    ["5. Publication", "Tableau Desktop Public Edition", "Serveur > Tableau Public > Enregistrer"]],
            h_choix="Choix techniques",
            choix="Agréger plutôt que charger les {total} trajets ramène la table à {lignes} lignes et garde le classeur "
                  "sous 1 Mo, compatible avec GitHub et Google Sheets. La durée moyenne y est donc une moyenne pondérée : "
                  "somme des minutes divisée par la somme des trajets. Les filtres sont des filtres de contexte, pour que "
                  "les indicateurs « le plus actif / le plus chargé », calculés avec des expressions LOD, restent justes "
                  "quand on filtre.",
            h_tailles="Deux tailles de tableau de bord",
            tailles="Le classeur 1280 × 720 est la version publiée sur Tableau Public. Le classeur 1920 × 1080, destiné au "
                    "mode présentation sur un écran Full HD, est généré à partir du premier par "
                    "<b>Code/creer_version_presentation.py</b> : la mise en page suit (coordonnées relatives) et les "
                    "polices sont agrandies × 1,5.",
            h_credits="Crédits",
            credits="Design original : Jhermien Paul Alejandria (projet « Cyclistic Bike-Share Customer Dashboard »). "
                    "Données : Divvy / Lyft Bikes and Scooters, LLC, licence Divvy Data License Agreement. Cyclistic est le "
                    "nom fictif utilisé par l'étude de cas Google Data Analytics. Adaptation, traduction, pipeline de "
                    "données et automatisation : Moise Hounmenou.",
            sans_donnees="Les chiffres seront ajoutés après le premier chargement des données Divvy.",
        )
    else:
        T = dict(
            pied="Cyclistic · customer analysis · Tableau · documentation",
            titre_pdf="Cyclistic — Customer Analysis — Documentation",
            couverture=("Built with Tableau", "Cyclistic · customer analysis"),
            titre="Cyclistic: how do annual members and casual riders use bike-share differently?",
            intro="Cyclistic is the Chicago bike-share service from the Google Data Analytics certificate case study. "
                  "Management wants to convert casual riders into annual members, which first requires understanding how "
                  "the two groups ride. This Tableau dashboard compares their trips by hour, day, month and bike type, "
                  "using the real Divvy data for the last twelve months, refreshed automatically. The dashboard itself is "
                  "in French; this document explains it in English.",
            demo="This PDF was generated from the demo data. Run it again after the first Divvy data load.",
            resume="Period: {debut} – {fin} · {total} trips · {part_ab} by members · average duration {duree_ab} min "
                   "(members) vs {duree_occ} min (casual riders).",
            h_lire="Reading the dashboard",
            lire="The header shows five KPIs: most active rider type, most used bike, peak hour, busiest day and busiest "
                 "month. The filters on the left (rider type, bike type, hour, day, month) apply to the whole dashboard, "
                 "KPIs included. The centre compares trip volumes, the right-hand side trip durations. The data period is "
                 "shown at the bottom left. French labels: <i>Abonnés</i> = members, <i>Occasionnels</i> = casual riders, "
                 "<i>Trajets</i> = trips, <i>Durée moyenne</i> = average duration.",
            h_vue="Overview", cap1=("Customer analysis dashboard (Analyse clients)", "Customer analysis"),
            vue="The donut chart splits trips between members ({part_ab}) and casual riders ({part_occ}). Electric bikes "
                "dominate ({part_elec} of trips). The hourly curves reveal two distinct patterns: members have a morning "
                "peak (8 am: {matin_ab} of their trips, vs {matin_occ} for casual riders) and a second, larger one at "
                "{pic_ab}; casual riders build up steadily through the afternoon to {pic_occ}. Summer accounts for "
                "{part_ete} of trips and winter only {part_hiver}; the busiest month is {mois_max}.",
            h_occ="Focus on casual riders", cap2=("Filter: casual riders", "Casual riders filter"),
            occ="With only casual riders selected, the KPIs recalculate: the busiest day becomes {jour_occ} (vs {jour_ab} "
                "for members). Saturday and Sunday account for {we_occ} of their trips, vs {we_ab} for members. Their trips "
                "last {duree_occ} min on average, {ratio} times as long as members' trips: a clear sign of leisure use.",
            h_we="Weekends", cap3=("Filter: Saturday and Sunday", "Weekend filter"),
            we="At weekends the volume gap between the two groups narrows and the duration gap widens: {we_duree_occ} min "
               "on average for casual riders vs {we_duree_ab} min for members. This is the best time for a membership "
               "conversion campaign.",
            h_reco="Recommendations",
            reco=[["Finding", "Proposed action"],
                  ["Casual riders ride more at weekends and in the afternoon than members", "A weekend or seasonal membership, promoted at stations on Saturdays"],
                  ["Their trips are longer", "Show how much a membership saves on long trips (in-app savings calculator)"],
                  ["Strong seasonality (spring–summer)", "Launch campaigns in April–May, ahead of the summer peak"],
                  ["Members take short trips during commuting hours", "Target casual riders who already ride on weekdays at peak hours: they are closest to membership"]],
            h_donnees="Data and refresh",
            donnees="The notebook <b>Code/Mise_a_jour_donnees_Cyclistic.ipynb</b> downloads the monthly files published by "
                    "Divvy, cleans them (duplicates, missing values, trips shorter than one minute or longer than 24 hours, "
                    "starts outside the file's month), then aggregates trips by date, hour, rider type and bike type. Eleven "
                    "checks block the write if anything is inconsistent, and a quality report lists the rows removed each "
                    "month.",
            etapes=[["Step", "Tool", "Role"],
                    ["1. Scheduling", "Windows Task Scheduler", "runs <b>cron_cyclistic.bat</b> every day at 00:30"],
                    ["2. Data", "run_notebook.py + notebook", "detects a new Divvy month; otherwise stops without writing anything"],
                    ["3. Workbooks", "actualiser_twbx.py (Hyper API)", "updates the extract and the period label in both .twbx files, without opening Tableau"],
                    ["4. Copy", "robocopy", "copies Data Source to OneDrive\\Fichier_Tableau\\&lt;project&gt;"],
                    ["5. Publishing", "Tableau Desktop Public Edition", "Server > Tableau Public > Save"]],
            h_choix="Technical choices",
            choix="Aggregating rather than loading all {total} trips brings the table down to {lignes} rows and keeps the "
                  "workbook under 1 MB, compatible with GitHub and Google Sheets. Average duration is therefore a weighted "
                  "average: total minutes divided by total trips. Filters are context filters, so that the \"most active / "
                  "busiest\" KPIs, computed with LOD expressions, stay correct when filtering.",
            h_tailles="Two dashboard sizes",
            tailles="The 1280 × 720 workbook is the version published on Tableau Public. The 1920 × 1080 workbook, for "
                    "presentation mode on a Full HD screen, is generated from the first one by "
                    "<b>Code/creer_version_presentation.py</b>: the layout follows (relative coordinates) and fonts are "
                    "scaled by 1.5.",
            h_credits="Credits",
            credits="Original design: Jhermien Paul Alejandria (\"Cyclistic Bike-Share Customer Dashboard\"). Data: Divvy / "
                    "Lyft Bikes and Scooters, LLC, under the Divvy Data License Agreement. Cyclistic is the fictional name "
                    "used in the Google Data Analytics case study. Adaptation, French translation, data pipeline and "
                    "automation: Moise Hounmenou.",
            sans_donnees="Figures will be added after the first Divvy data load.",
        )
    if v:
        for k in ["resume", "vue", "occ", "we", "choix"]:
            T[k] = T[k].format(**v)
    else:
        for k in ["resume", "vue", "occ", "we"]:
            T[k] = T["sans_donnees"]
        T["choix"] = T["choix"].replace("{total} ", "").replace("{lignes}", "~35 000" if lang == "fr" else "~35,000")
    return T


# ------------------------------------------------------------------ construction
def construire(lang, ch):
    T = textes(lang, ch)
    sortie = ICI / f"Documentation_Cyclistic_{lang.upper()}.pdf"
    st = []
    st += capture("00_couverture.png", *T["couverture"], lang)
    st.append(Paragraph(T["titre"], S["titre"]))
    st += [auteur(lang), Paragraph(date(dt.date.today(), lang), S["petit"]), Spacer(1, 6)]
    st.append(Paragraph(T["intro"], S["corps"]))
    if ch and ch["source"] == "Démo":
        st.append(Paragraph(f"<font color='#B3261E'>{T['demo']}</font>", S["petit"]))
    st.append(Paragraph(T["resume"], S["petit"]))
    st += [separateur(), Paragraph(T["h_lire"], S["h1"]), Paragraph(T["lire"], S["corps"])]

    st += [PageBreak(), Paragraph(T["h_vue"], S["h1"])]
    st += capture("01_analyse_clients.png", *T["cap1"], lang)
    st.append(Paragraph(T["vue"], S["corps"]))

    st += [PageBreak(), Paragraph(T["h_occ"], S["h1"])]
    st += capture("02_filtre_occasionnels.png", *T["cap2"], lang)
    st.append(Paragraph(T["occ"], S["corps"]))

    st += [PageBreak(), Paragraph(T["h_we"], S["h1"])]
    st += capture("03_filtre_week_end.png", *T["cap3"], lang)
    st.append(Paragraph(T["we"], S["corps"]))

    st += [PageBreak(), Paragraph(T["h_reco"], S["h1"]), tableau(T["reco"], [0.45, 0.55])]
    st += [Paragraph(T["h_donnees"], S["h1"]), Paragraph(T["donnees"], S["corps"]),
           tableau(T["etapes"], [0.2, 0.32, 0.48])]

    st += [PageBreak(), Paragraph(T["h_choix"], S["h1"]), Paragraph(T["choix"], S["corps"]),
           Paragraph(T["h_tailles"], S["h2"]), Paragraph(T["tailles"], S["corps"]),
           Paragraph(T["h_credits"], S["h2"]), Paragraph(T["credits"], S["corps"])]

    doc = SimpleDocTemplate(str(sortie), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm,
                            bottomMargin=20 * mm, title=T["titre_pdf"], author=AUTEUR, lang=lang)
    pied = pied_de_page(T["pied"])
    doc.build(st, onFirstPage=pied, onLaterPages=pied)
    print(f"PDF écrit : {sortie}")


if __name__ == "__main__":
    langues = [a.lower() for a in sys.argv[1:]] or ["fr", "en"]
    if not set(langues) <= {"fr", "en"}:
        sys.exit("Langues possibles : fr, en")
    ch = chiffres()
    for lg in langues:
        construire(lg, ch)
