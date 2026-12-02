"""Étape 7 (à la maison) : le classement, en SQL puis dans les deux dépôts."""
import base
from conftest import CLASSEMENT


def test_classement_sql(conn_remplie):
    assert base.classement(conn_remplie) == CLASSEMENT


def test_classement_base_sans_releve(conn, machines):
    for fiche in machines.values():
        base.ajouter_machine(conn, fiche)
    assert base.classement(conn) == [("M-01", 0), ("M-02", 0), ("M-03", 0), ("M-04", 0), ("M-05", 0)]


def test_classement_des_depots(depot):
    assert depot.classement() == CLASSEMENT
