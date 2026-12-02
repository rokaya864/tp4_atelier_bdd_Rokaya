"""Étape 2 : insérer sans injection."""
import sqlite3
from datetime import datetime

import pytest

import base


def compter(conn, table):
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_ajouter_et_chercher_machine(conn, machines):
    base.ajouter_machine(conn, machines["M-03"])
    ligne = base.chercher_machine(conn, "M-03")
    assert ligne["nom"] == "Presse hydraulique" and ligne["vib_max"] == 6.0
    assert ligne["derniere_revision"] is None
    assert base.chercher_machine(conn, "M-99") is None


def test_machine_en_double(conn, machines):
    base.ajouter_machine(conn, machines["M-01"])
    with pytest.raises(sqlite3.IntegrityError):
        base.ajouter_machine(conn, machines["M-01"])


def test_ajouter_releves(conn, machines):
    base.ajouter_machine(conn, machines["M-01"])
    n = base.ajouter_releves(conn, [("M-01", datetime(2026, 10, 12, 8, 0), 52.3, 2.1),
                                    ("M-01", datetime(2026, 10, 12, 9, 0), 58.9, 2.6)])
    assert n == 2
    lignes = conn.execute("SELECT machine_id, horodatage, temperature, vibration FROM releves").fetchall()
    assert [tuple(l) for l in lignes] == [("M-01", "2026-10-12 08:00", 52.3, 2.1),
                                          ("M-01", "2026-10-12 09:00", 58.9, 2.6)]


def test_importer(conn, machines, releves):
    assert base.importer(conn, machines, releves) == 14
    assert compter(conn, "machines") == 5 and compter(conn, "releves") == 14


def test_importer_tout_ou_rien(conn, machines, releves):
    releves = releves + [("M-99", datetime(2026, 10, 12, 13, 0), 50.0, 1.0)]    # machine inconnue
    with pytest.raises(sqlite3.IntegrityError):
        base.importer(conn, machines, releves)
    assert compter(conn, "machines") == 0 and compter(conn, "releves") == 0


def test_pas_d_injection(conn_remplie):
    assert base.chercher_machine(conn_remplie, "x' OR '1'='1") is None
    assert base.chercher_machine(conn_remplie, "M-0'1") is None


def test_la_version_dangereuse_est_vraiment_dangereuse(conn_remplie):
    assert len(base.chercher_machine_dangereuse(conn_remplie, "x' OR '1'='1")) == 5
