"""Étape 1 : la connexion et le schéma."""
import sqlite3

import pytest

import base


def colonnes(conn, table):
    return [ligne[1] for ligne in conn.execute(f"PRAGMA table_info({table})")]


@pytest.fixture
def nue():
    """Une connexion sans schéma."""
    conn = base.connecter()
    yield conn
    conn.close()


def test_connexion_en_memoire(nue):
    assert isinstance(nue, sqlite3.Connection)


def test_lignes_comme_des_dictionnaires(nue):
    ligne = nue.execute("SELECT 1 AS un, 'deux' AS deux").fetchone()
    assert ligne["un"] == 1 and ligne["deux"] == "deux"


def test_cles_etrangeres_activees(nue):
    assert nue.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_fichier_sur_disque(tmp_path):
    conn = base.connecter(tmp_path / "test.db")
    base.creer_schema(conn)
    conn.close()
    assert (tmp_path / "test.db").exists()


def test_trois_tables(conn):
    tables = {ligne[0] for ligne in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
              if not ligne[0].startswith("sqlite_")}      # sqlite_sequence existe si on utilise AUTOINCREMENT
    assert tables == {"machines", "releves", "interventions"}


def test_colonnes_releves(conn):
    assert colonnes(conn, "releves") == ["id", "machine_id", "horodatage", "temperature", "vibration"]


def test_colonnes_interventions(conn):
    assert colonnes(conn, "interventions") == ["id", "machine_id", "date", "technicien", "duree_min"]


def test_schema_cree_deux_fois(conn):
    base.creer_schema(conn)          # IF NOT EXISTS : aucune erreur


def test_cle_etrangere_des_releves(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO releves (machine_id, horodatage, temperature, vibration) "
                     "VALUES ('M-99', '2026-10-12 08:00', 50, 2)")


def test_cle_etrangere_des_interventions(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO interventions (machine_id, date, technicien, duree_min) "
                     "VALUES ('M-99', '2026-10-13', 'Sara', 30)")


def test_contraintes(conn):
    conn.execute("INSERT INTO machines (id, nom, atelier, temp_max, vib_max) VALUES ('M-01', 'Tour', 'U', 70, 4.5)")
    with pytest.raises(sqlite3.IntegrityError):          # vibration négative
        conn.execute("INSERT INTO releves (machine_id, horodatage, temperature, vibration) "
                     "VALUES ('M-01', '2026-10-12 08:00', 50, -1)")
    with pytest.raises(sqlite3.IntegrityError):          # température absente
        conn.execute("INSERT INTO releves (machine_id, horodatage, vibration) VALUES ('M-01', '2026-10-12', 2)")
    with pytest.raises(sqlite3.IntegrityError):          # durée nulle
        conn.execute("INSERT INTO interventions (machine_id, date, technicien, duree_min) "
                     "VALUES ('M-01', '2026-10-13', 'Sara', 0)")
