import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from exceptions import MachineInconnue
from modeles import Machine


def test_intervention_orm(depot_orm):
    numero = depot_orm.enregistrer_intervention("M-02", "2026-10-13", "Sara", 45)
    assert numero == 1
    with Session(depot_orm.moteur) as session:
        assert session.get(Machine, "M-02").derniere_revision == "2026-10-13"


def test_intervention_machine_inconnue(depot_orm):
    with pytest.raises(MachineInconnue):
        depot_orm.enregistrer_intervention("M-99", "2026-10-13", "Sara", 45)


def test_intervention_tout_ou_rien(depot_orm):
    with pytest.raises(IntegrityError):
        depot_orm.enregistrer_intervention("M-04", "2026-10-14", "Youssef", 0)
    with Session(depot_orm.moteur) as session:
        assert session.get(Machine, "M-04").derniere_revision is None