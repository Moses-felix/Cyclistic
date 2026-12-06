"""Exécute les cellules de code d'un notebook Jupyter sans Jupyter (tâche planifiée).

Usage :
  python run_notebook.py <notebook.ipynb> [--dossier <chemin>] [--set NOM=VALEUR ...] [--simulation]

  --dossier <chemin> : dossier de travail pendant l'exécution
  --set NOM=VALEUR   : remplace la ligne « NOM = ... » de la cellule de paramètres
                       (ex. --set "DOSSIER_SOURCE=D:\\Projet\\Data Source"). Répétable.
                       VALEUR est lue comme un littéral Python (True, None, 42...), sinon comme du texte.
  --simulation       : force SIMULATION = True (calcule et contrôle sans rien écrire)

Les lignes « magiques » Jupyter (%pip, !commande...) sont ignorées.
Code de sortie : 0 si tout s'est bien passé, 1 en cas d'erreur (trace dans le journal).
"""
import ast
import json
import os
import re
import sys
import traceback
from datetime import datetime

try:                                   # pas de fenêtre graphique en tâche planifiée
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.show = lambda *a, **k: None
except ImportError:
    pass


def display(*objs, **_):
    for o in objs:
        print(o.to_string() if hasattr(o, "to_string") else o)


def sans_magie(src):
    return "\n".join("# (ignoré) " + l if l.lstrip().startswith(("%", "!")) else l for l in src.splitlines())


def valeur(texte):
    try:
        return ast.literal_eval(texte)
    except (ValueError, SyntaxError):
        return texte


def lire_arguments(args):
    if not args or args[0].startswith("--"):
        sys.exit(__doc__)
    notebook, dossier, forcer, simulation = args[0], None, {}, False
    i = 1
    while i < len(args):
        a = args[i]
        if a == "--dossier":
            dossier = args[i + 1]; i += 2
        elif a == "--set":
            nom, _, v = args[i + 1].partition("=")
            forcer[nom.strip()] = valeur(v); i += 2
        elif a == "--simulation":
            simulation = True; i += 1
        else:
            sys.exit(f"Argument inconnu : {a}\n{__doc__}")
    return notebook, dossier, forcer, simulation


def appliquer(src, forcer, restants):
    for nom in list(restants):
        motif = re.compile(rf"^{re.escape(nom)}\s*=(?!=).*$", re.M)
        if motif.search(src):
            src = motif.sub(lambda _: f"{nom} = {forcer[nom]!r}  # forcé par run_notebook.py", src, count=1)
            print(f"[paramètre] {nom} = {forcer[nom]!r}")
            restants.discard(nom)
    return src


def main():
    notebook, dossier, forcer, simulation = lire_arguments(sys.argv[1:])
    chemin = os.path.abspath(notebook)
    with open(chemin, encoding="utf-8") as f:
        nb = json.load(f)
    print(f"===== {datetime.now():%Y-%m-%d %H:%M:%S} | {os.path.basename(chemin)} =====")
    sys.path.insert(0, os.path.dirname(chemin))          # pour « import generateur »
    if dossier:
        os.chdir(dossier)
    print(f"Dossier de travail : {os.getcwd()}")
    obligatoires = set(forcer)
    if simulation:
        forcer["SIMULATION"] = True
    restants = set(forcer)
    ns = {"__name__": "__main__", "display": display}
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        src = sans_magie("".join(cell["source"]))
        if not src.strip():
            continue
        if restants:
            src = appliquer(src, forcer, restants)
        exec(compile(src, f"<cellule {i}>", "exec"), ns)
    for nom in sorted(restants & obligatoires):
        print(f"[attention] paramètre {nom} introuvable dans le notebook : --set ignoré")
    print(f"===== {datetime.now():%Y-%m-%d %H:%M:%S} | Terminé avec succès =====\n")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except BaseException:
        traceback.print_exc(file=sys.stdout)
        print(f"===== {datetime.now():%Y-%m-%d %H:%M:%S} | ÉCHEC =====\n")
        sys.exit(1)
