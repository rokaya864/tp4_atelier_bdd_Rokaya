"""Lecture des fichiers de l'atelier (fourni) : c'est le code que vous avez écrit au TP 2.

charger_machines(chemin)          -> {identifiant: fiche}
lire_releves(chemin, machines)    -> (relevés valides, erreurs)
Un relevé est un tuple (machine, horodatage, temperature, vibration), avec un datetime.
"""
import csv
import json
import math
from datetime import datetime
from pathlib import Path

from exceptions import FichierInvalide, ReleveInvalide

COLONNES = ("machine", "horodatage", "temperature", "vibration")
Releve = tuple[str, datetime, float, float]


def charger_machines(chemin: Path) -> dict[str, dict]:
    """Lit machines.json et renvoie {identifiant: fiche}. FichierInvalide si un identifiant est en double."""
    with open(chemin, encoding="utf-8") as f:
        liste = json.load(f)
    machines = {}
    for fiche in liste:
        if fiche["id"] in machines:
            raise FichierInvalide(f"identifiant en double : {fiche['id']}")
        machines[fiche["id"]] = fiche
    return machines


def lire_nombre(texte: str, champ: str, numero: int) -> float:
    """Convertit "52,3" en 52.3 ; lève ReleveInvalide si la valeur est vide ou non numérique."""
    texte = texte.strip()
    if not texte:
        raise ReleveInvalide("valeur manquante", numero, champ)
    try:
        valeur = float(texte.replace(",", "."))
    except ValueError:
        raise ReleveInvalide(f"valeur non numérique : {texte!r}", numero, champ) from None
    if not math.isfinite(valeur):
        raise ReleveInvalide(f"valeur non finie : {texte!r}", numero, champ)
    return valeur


def parser_releve(brut: dict[str, str], numero: int, machines: dict[str, dict]) -> Releve:
    """Transforme une ligne brute du CSV en relevé typé ; ReleveInvalide au premier problème."""
    machine = brut["machine"].strip().upper()
    if machine not in machines:
        raise ReleveInvalide(f"machine inconnue : {machine!r}", numero, "machine")
    try:
        horodatage = datetime.fromisoformat(brut["horodatage"].strip())
    except ValueError:
        raise ReleveInvalide(f"horodatage invalide : {brut['horodatage']!r}", numero, "horodatage") from None
    temperature = lire_nombre(brut["temperature"], "temperature", numero)
    vibration = lire_nombre(brut["vibration"], "vibration", numero)
    if vibration < 0:
        raise ReleveInvalide(f"vibration négative : {vibration}", numero, "vibration")
    return machine, horodatage, temperature, vibration


def lignes_csv(chemin: Path):
    """Générateur : (numero, ligne_brute) pour chaque ligne de données du CSV."""
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        lecteur = csv.DictReader(f, delimiter=";")
        manquantes = [c for c in COLONNES if c not in (lecteur.fieldnames or [])]
        if manquantes:
            raise FichierInvalide(f"colonnes manquantes : {', '.join(manquantes)}")
        for numero, brut in enumerate(lecteur, start=2):
            yield numero, brut


def lire_releves(chemin: Path, machines: dict[str, dict]) -> tuple[list[Releve], list[ReleveInvalide]]:
    """Lit tout le fichier et renvoie (releves_valides, erreurs) sans s'arrêter sur une ligne invalide."""
    releves, erreurs = [], []
    for numero, brut in lignes_csv(chemin):
        try:
            releves.append(parser_releve(brut, numero, machines))
        except ReleveInvalide as err:
            erreurs.append(err)
    return releves, erreurs
