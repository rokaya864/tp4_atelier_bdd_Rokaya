"""La base de maintenance avec sqlite3."""
import sqlite3

from exceptions import MachineInconnue

FORMAT_DATE = "%Y-%m-%d %H:%M"

SCHEMA = """
CREATE TABLE IF NOT EXISTS machines (
    id                TEXT PRIMARY KEY,
    nom               TEXT NOT NULL,
    atelier           TEXT NOT NULL,
    temp_max          REAL NOT NULL,
    vib_max           REAL NOT NULL,
    derniere_revision TEXT
);

CREATE TABLE IF NOT EXISTS releves (
    id          INTEGER PRIMARY KEY,
    machine_id  TEXT NOT NULL REFERENCES machines(id),
    horodatage  TEXT NOT NULL,
    temperature REAL NOT NULL,
    vibration   REAL NOT NULL CHECK (vibration >= 0)
);

CREATE TABLE IF NOT EXISTS interventions (
    id         INTEGER PRIMARY KEY,
    machine_id TEXT NOT NULL REFERENCES machines(id),
    date       TEXT NOT NULL,
    technicien TEXT NOT NULL,
    duree_min  INTEGER NOT NULL CHECK (duree_min > 0)
);
"""


def connecter(chemin=":memory:"):
    conn = sqlite3.connect(chemin)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def creer_schema(conn):
    conn.executescript(SCHEMA)


def ajouter_machine(conn, fiche):
    conn.execute(
        "INSERT INTO machines (id, nom, atelier, temp_max, vib_max) "
        "VALUES (?, ?, ?, ?, ?)",
        (fiche["id"], fiche["nom"], fiche["atelier"],
         fiche["temp_max"], fiche["vib_max"]),
    )


def ajouter_releves(conn, releves):
    lignes = [
        (machine, horodatage.strftime(FORMAT_DATE), temperature, vibration)
        for machine, horodatage, temperature, vibration in releves
    ]
    conn.executemany(
        "INSERT INTO releves (machine_id, horodatage, temperature, vibration) "
        "VALUES (?, ?, ?, ?)",
        lignes,
    )
    return len(lignes)


def importer(conn, machines, releves):
    with conn:
        for fiche in machines.values():
            ajouter_machine(conn, fiche)
        return ajouter_releves(conn, releves)


def chercher_machine(conn, identifiant):
    return conn.execute(
        "SELECT * FROM machines WHERE id = ?", (identifiant,)
    ).fetchone()


def chercher_machine_dangereuse(conn, identifiant):
    return conn.execute(
        f"SELECT * FROM machines WHERE id = '{identifiant}'"
    ).fetchall()


def moyennes(conn):
    requete = (
        "SELECT machine_id, ROUND(AVG(temperature), 1), ROUND(AVG(vibration), 2) "
        "FROM releves GROUP BY machine_id ORDER BY machine_id"
    )
    return {ligne[0]: (ligne[1], ligne[2]) for ligne in conn.execute(requete)}


def alertes(conn):
    requete = ("SELECT r.machine_id, r.horodatage FROM releves AS r "
               "JOIN machines AS m ON m.id = r.machine_id "
               "WHERE r.temperature > m.temp_max OR r.vibration > m.vib_max "
               "ORDER BY r.horodatage, r.machine_id")
    return [tuple(ligne) for ligne in conn.execute(requete)]


def releves_de(conn, machine_id):
    requete = ("SELECT horodatage, temperature, vibration FROM releves "
               "WHERE machine_id = ? ORDER BY horodatage")
    return [tuple(ligne) for ligne in conn.execute(requete, (machine_id,))]


def machines_silencieuses(conn):
    requete = ("SELECT m.id FROM machines AS m "
               "LEFT JOIN releves AS r ON r.machine_id = m.id "
               "WHERE r.id IS NULL ORDER BY m.id")
    return [ligne[0] for ligne in conn.execute(requete)]

def enregistrer_intervention(conn, machine_id, date, technicien, duree_min):
    with conn:
        curseur = conn.execute(
            "UPDATE machines SET derniere_revision = ? WHERE id = ?",
            (date, machine_id))
        if curseur.rowcount == 0:
            raise MachineInconnue(machine_id)
        curseur = conn.execute(
            "INSERT INTO interventions (machine_id, date, technicien, duree_min) "
            "VALUES (?, ?, ?, ?)",
            (machine_id, date, technicien, duree_min))
        return curseur.lastrowid


def classement(conn):
    raise NotImplementedError("à compléter")
