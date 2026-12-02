"""La base de maintenance avec sqlite3 : schéma, insertions, requêtes et transactions."""
import sqlite3

from exceptions import MachineInconnue

FORMAT_DATE = "%Y-%m-%d %H:%M"      # les dates sont rangées en texte : "2026-10-12 08:00"

# --- Étape 1 : le schéma -------------------------------------------------------------------------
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


def connecter(chemin=":memory:") -> sqlite3.Connection:
    """Ouvre la base (en mémoire par défaut) et renvoie la connexion.

    Les lignes lues se comportent comme des dictionnaires (sqlite3.Row), et les clés étrangères
    sont vérifiées (SQLite ne le fait pas par défaut).
    """
    conn = sqlite3.connect(chemin)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def creer_schema(conn: sqlite3.Connection) -> None:
    """Crée les tables si elles n'existent pas encore (fourni)."""
    conn.executescript(SCHEMA)


# --- Étape 2 : insérer sans injection ------------------------------------------------------------
def ajouter_machine(conn: sqlite3.Connection, fiche: dict) -> None:
    """Insère une machine à partir de sa fiche JSON (requête paramétrée)."""
    raise NotImplementedError("à compléter")


def ajouter_releves(conn: sqlite3.Connection, releves: list) -> int:
    """Insère les relevés (horodatage en FORMAT_DATE) en un executemany ; renvoie leur nombre."""
    raise NotImplementedError("à compléter")


def importer(conn: sqlite3.Connection, machines: dict[str, dict], releves: list) -> int:
    """Tout ou rien : machines puis relevés, en une seule transaction. Renvoie le nombre de relevés."""
    raise NotImplementedError("à compléter")


def chercher_machine(conn: sqlite3.Connection, identifiant: str) -> "sqlite3.Row | None":
    """La ligne de la machine, ou None. Requête paramétrée : aucune injection possible."""
    raise NotImplementedError("à compléter")


def chercher_machine_dangereuse(conn: sqlite3.Connection, identifiant: str) -> list:
    """NE JAMAIS ÉCRIRE ÇA (fourni pour la démonstration) : la valeur est collée dans le texte SQL."""
    return conn.execute(f"SELECT * FROM machines WHERE id = '{identifiant}'").fetchall()


# --- Étape 3 : interroger ------------------------------------------------------------------------
def moyennes(conn: sqlite3.Connection) -> dict[str, tuple[float, float]]:
    """{machine: (température moyenne à 0,1 près, vibration moyenne à 0,01 près)}, par machine."""
    raise NotImplementedError("à compléter")


def alertes(conn: sqlite3.Connection) -> list[tuple[str, str]]:
    """Relevés au-dessus d'un seuil de leur machine : [(machine, horodatage)], par date et machine."""
    raise NotImplementedError("à compléter")


def releves_de(conn: sqlite3.Connection, machine_id: str) -> list[tuple[str, float, float]]:
    """Les relevés d'une machine, du plus ancien au plus récent : [(horodatage, temp., vibration)]."""
    raise NotImplementedError("à compléter")


def machines_silencieuses(conn: sqlite3.Connection) -> list[str]:
    """Les machines sans aucun relevé, triées."""
    raise NotImplementedError("à compléter")


# --- Étape 4 : une transaction -------------------------------------------------------------------
def enregistrer_intervention(conn: sqlite3.Connection, machine_id: str, date: str, technicien: str,
                             duree_min: int) -> int:
    """Tout ou rien : met à jour la dernière révision de la machine ET ajoute l'intervention.

    MachineInconnue si la machine n'existe pas. Si l'insertion échoue (durée nulle ou négative :
    sqlite3.IntegrityError), la mise à jour est annulée. Renvoie l'identifiant de l'intervention.
    """
    raise NotImplementedError("à compléter")


# --- Étape 7 : le classement ---------------------------------------------------------------------
def classement(conn: sqlite3.Connection) -> list[tuple[str, int]]:
    """[(machine, nombre de relevés en alerte)] pour TOUTES les machines, la plus alertée d'abord,
    à égalité par identifiant."""
    raise NotImplementedError("à compléter")