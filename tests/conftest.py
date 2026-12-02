"""Données et bases partagées par les tests. Toutes les bases de test sont en mémoire : rien n'est écrit
sur le disque, et chaque test repart d'une base neuve."""
from pathlib import Path

import pytest

DONNEES = Path(__file__).resolve().parent.parent / "donnees"

MOYENNES = {"M-01": (63.6, 3.86), "M-02": (72.7, 3.73), "M-03": (49.6, 5.57), "M-04": (83.9, 3.17)}
ALERTES = [("M-02", "2026-10-12 09:00"), ("M-03", "2026-10-12 09:00"), ("M-01", "2026-10-12 10:00"),
           ("M-02", "2026-10-12 10:00"), ("M-01", "2026-10-12 11:00"), ("M-04", "2026-10-12 11:00")]
RELEVES_M01 = [("2026-10-12 08:00", 52.3, 2.1), ("2026-10-12 09:00", 58.9, 2.6), ("2026-10-12 10:00", 66.2, 4.9),
               ("2026-10-12 11:00", 71.4, 5.3), ("2026-10-12 12:00", 69.0, 4.4)]
CLASSEMENT = [("M-01", 2), ("M-02", 2), ("M-03", 1), ("M-04", 1), ("M-05", 0)]


@pytest.fixture
def machines():
    from lecture import charger_machines
    return charger_machines(DONNEES / "machines.json")


@pytest.fixture
def releves(machines):
    from lecture import lire_releves
    return lire_releves(DONNEES / "releves.csv", machines)[0]


@pytest.fixture
def conn():
    """Une base sqlite3 vide, en mémoire, avec le schéma."""
    import base
    connexion = base.connecter()
    base.creer_schema(connexion)
    yield connexion
    connexion.close()


@pytest.fixture
def conn_remplie(conn, machines, releves):
    """La même base, avec les 5 machines et les 14 relevés valides du TP 2."""
    import base
    base.importer(conn, machines, releves)
    return conn


@pytest.fixture
def modeles():
    """Le module modeles (étape 5)."""
    import modeles
    return modeles


@pytest.fixture
def depot_orm(machines, releves):
    """Un DepotORM en mémoire, rempli."""
    import depots
    with depots.DepotORM() as depot:
        depot.ajouter_machines(machines)
        depot.importer_releves(releves)
        yield depot


@pytest.fixture(params=["DepotSQL", "DepotORM"])
def depot(request, machines, releves):
    """Chaque test qui l'utilise est lancé deux fois : avec DepotSQL, puis avec DepotORM."""
    import depots
    with getattr(depots, request.param)() as depot:
        depot.ajouter_machines(machines)
        depot.importer_releves(releves)
        yield depot
