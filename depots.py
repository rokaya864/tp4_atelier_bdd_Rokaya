"""Le patron Dépôt : une seule interface, deux façons de stocker (sqlite3 et SQLAlchemy).

Le reste du programme ne parle qu'à un Depot : il ne sait pas s'il y a du SQL écrit à la main ou un ORM
derrière, ni si la base est un fichier ou en mémoire.
"""
from abc import ABC, abstractmethod

from sqlalchemy import and_, create_engine, func, or_, select
from sqlalchemy.orm import Session

import base
from exceptions import MachineInconnue
from modeles import Base, Machine, Releve


class Depot(ABC):
    """Ce que le programme a le droit de demander à la base (fourni)."""

    @abstractmethod
    def ajouter_machines(self, machines: dict[str, dict]) -> None:
        """Enregistre les machines, toutes ou aucune."""

    @abstractmethod
    def importer_releves(self, releves: list) -> int:
        """Enregistre les relevés, tous ou aucun ; renvoie leur nombre."""

    @abstractmethod
    def moyennes(self) -> dict[str, tuple[float, float]]:
        """{machine: (température moyenne à 0,1 près, vibration moyenne à 0,01 près)}, triées."""

    @abstractmethod
    def alertes(self) -> list[tuple[str, str]]:
        """[(machine, horodatage)] des relevés au-dessus d'un seuil, par date puis machine."""

    @abstractmethod
    def releves_de(self, machine_id: str) -> list[tuple[str, float, float]]:
        """[(horodatage, température, vibration)] dans l'ordre ; MachineInconnue sinon."""

    @abstractmethod
    def classement(self) -> list[tuple[str, int]]:
        """[(machine, nombre de relevés en alerte)] pour toutes les machines, plus alertée d'abord."""

    @abstractmethod
    def fermer(self) -> None:
        """Libère la connexion à la base."""

    def __enter__(self):
        return self

    def __exit__(self, *erreur):
        self.fermer()


# --- Étape 5 : le dépôt SQLAlchemy ---------------------------------------------------------------
class DepotORM(Depot):
    """Le dépôt écrit avec l'ORM : on manipule des objets Machine et Releve, pas du SQL."""

    def __init__(self, url: str = "sqlite://"):
        """"sqlite://" : une base en mémoire ; "sqlite:///atelier.db" : un fichier (fourni)."""
        self.moteur = create_engine(url)
        Base.metadata.create_all(self.moteur)

    def fermer(self):
        """Fourni."""
        self.moteur.dispose()

    def ajouter_machines(self, machines):
        """Une fiche JSON a exactement les noms de colonnes : Machine(**fiche)."""
        raise NotImplementedError("à compléter")

    def importer_releves(self, releves):
        raise NotImplementedError("à compléter")

    def moyennes(self):
        raise NotImplementedError("à compléter")

    def alertes(self):
        raise NotImplementedError("à compléter")

    def releves_de(self, machine_id):
        """On passe par la relation machine.releves : aucune requête écrite à la main."""
        raise NotImplementedError("à compléter")

    # --- Étape 7
    def classement(self):
        raise NotImplementedError("à compléter")


# --- Étape 6 : le dépôt sqlite3 et le rapport ----------------------------------------------------
class DepotSQL(Depot):
    """Le dépôt écrit avec sqlite3 : il réutilise les fonctions de base.py."""

    def __init__(self, chemin=":memory:"):
        """Ouvre la base et crée le schéma (fourni)."""
        self.conn = base.connecter(chemin)
        base.creer_schema(self.conn)

    def fermer(self):
        """Fourni."""
        self.conn.close()

    def ajouter_machines(self, machines):
        raise NotImplementedError("à compléter")

    def importer_releves(self, releves):
        raise NotImplementedError("à compléter")

    def moyennes(self):
        raise NotImplementedError("à compléter")

    def alertes(self):
        raise NotImplementedError("à compléter")

    def releves_de(self, machine_id):
        raise NotImplementedError("à compléter")

    # --- Étape 7
    def classement(self):
        raise NotImplementedError("à compléter")


def rapport(depot: Depot) -> str:
    """Le texte du rapport, construit uniquement avec les méthodes de Depot (polymorphisme)."""
    raise NotImplementedError("à compléter")
