"""Étape 5 : l'ORM SQLAlchemy (le modèle Releve et le dépôt DepotORM)."""
from datetime import datetime

import pytest
from sqlalchemy import exc
from sqlalchemy.orm import Session

from conftest import ALERTES, MOYENNES, RELEVES_M01
from exceptions import MachineInconnue


def test_table_releves(modeles):
    table = modeles.Releve.__table__
    assert table.name == "releves"
    assert [c.name for c in table.columns] == ["id", "machine_id", "horodatage", "temperature", "vibration"]
    assert [fk.target_fullname for fk in table.c.machine_id.foreign_keys] == ["machines.id"]


def test_relation_dans_les_deux_sens(depot_orm, modeles):
    with Session(depot_orm.moteur) as session:
        machine = session.get(modeles.Machine, "M-03")
        assert machine.nom == "Presse hydraulique"
        assert len(machine.releves) == 3
        assert all(r.machine is machine for r in machine.releves)


def test_releves_de(depot_orm):
    assert depot_orm.releves_de("M-01") == RELEVES_M01
    assert depot_orm.releves_de("M-05") == []


def test_releves_de_machine_inconnue(depot_orm):
    with pytest.raises(MachineInconnue):
        depot_orm.releves_de("M-99")


def test_moyennes(depot_orm):
    assert depot_orm.moyennes() == MOYENNES


def test_alertes(depot_orm):
    assert depot_orm.alertes() == ALERTES


def test_import_tout_ou_rien(machines):
    import depots
    with depots.DepotORM() as depot:
        depot.ajouter_machines(machines)
        with pytest.raises(exc.IntegrityError):          # vibration négative : contrainte CHECK
            depot.importer_releves([("M-01", datetime(2026, 10, 12, 8, 0), 50.0, 2.0),
                                    ("M-01", datetime(2026, 10, 12, 9, 0), 50.0, -1.0)])
        assert depot.releves_de("M-01") == []
