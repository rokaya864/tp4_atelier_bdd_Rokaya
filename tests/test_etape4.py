"""Étape 4 : une transaction, tout ou rien."""
import sqlite3

import pytest

import base
from exceptions import MachineInconnue


def interventions(conn):
    return [tuple(l) for l in conn.execute("SELECT machine_id, date, technicien, duree_min FROM interventions")]


def test_intervention_enregistree(conn_remplie):
    numero = base.enregistrer_intervention(conn_remplie, "M-02", "2026-10-13", "Sara", 45)
    assert isinstance(numero, int)
    assert base.chercher_machine(conn_remplie, "M-02")["derniere_revision"] == "2026-10-13"
    assert interventions(conn_remplie) == [("M-02", "2026-10-13", "Sara", 45)]


def test_deux_interventions(conn_remplie):
    a = base.enregistrer_intervention(conn_remplie, "M-02", "2026-10-13", "Sara", 45)
    b = base.enregistrer_intervention(conn_remplie, "M-02", "2026-10-20", "Youssef", 30)
    assert a != b
    assert base.chercher_machine(conn_remplie, "M-02")["derniere_revision"] == "2026-10-20"


def test_machine_inconnue(conn_remplie):
    with pytest.raises(MachineInconnue, match="M-99"):
        base.enregistrer_intervention(conn_remplie, "M-99", "2026-10-13", "Sara", 45)
    assert interventions(conn_remplie) == []


def test_tout_ou_rien(conn_remplie):
    with pytest.raises(sqlite3.IntegrityError):
        base.enregistrer_intervention(conn_remplie, "M-02", "2026-10-13", "Sara", 0)
    assert base.chercher_machine(conn_remplie, "M-02")["derniere_revision"] is None    # mise à jour annulée
    assert interventions(conn_remplie) == []


def test_validee_sur_le_disque(tmp_path, machines):
    conn = base.connecter(tmp_path / "atelier.db")
    base.creer_schema(conn)
    base.importer(conn, machines, [])
    base.enregistrer_intervention(conn, "M-01", "2026-10-13", "Sara", 45)
    conn.close()
    autre = base.connecter(tmp_path / "atelier.db")         # une autre connexion voit la donnée
    assert base.chercher_machine(autre, "M-01")["derniere_revision"] == "2026-10-13"
    autre.close()
