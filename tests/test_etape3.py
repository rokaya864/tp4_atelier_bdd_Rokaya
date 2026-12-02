"""Étape 3 : interroger la base."""
import base
from conftest import ALERTES, MOYENNES, RELEVES_M01


def test_moyennes(conn_remplie):
    assert base.moyennes(conn_remplie) == MOYENNES
    assert list(base.moyennes(conn_remplie)) == ["M-01", "M-02", "M-03", "M-04"]


def test_moyennes_base_vide(conn):
    assert base.moyennes(conn) == {}


def test_alertes(conn_remplie):
    assert base.alertes(conn_remplie) == ALERTES


def test_seuil_strict(conn, machines):
    base.ajouter_machine(conn, machines["M-01"])          # temp_max 70, vib_max 4.5
    conn.execute("INSERT INTO releves (machine_id, horodatage, temperature, vibration) "
                 "VALUES ('M-01', '2026-10-12 08:00', 70, 4.5)")
    assert base.alertes(conn) == []


def test_releves_de(conn_remplie):
    assert base.releves_de(conn_remplie, "M-01") == RELEVES_M01
    assert base.releves_de(conn_remplie, "M-05") == []


def test_machines_silencieuses(conn_remplie):
    assert base.machines_silencieuses(conn_remplie) == ["M-05"]


def test_toutes_silencieuses(conn, machines):
    for fiche in machines.values():
        base.ajouter_machine(conn, fiche)
    assert base.machines_silencieuses(conn) == ["M-01", "M-02", "M-03", "M-04", "M-05"]


def test_ordre_independant_de_l_insertion(conn, machines, releves):
    base.importer(conn, machines, list(reversed(releves)))      # relevés insérés à l'envers
    assert base.alertes(conn) == ALERTES
    assert base.releves_de(conn, "M-01") == RELEVES_M01
