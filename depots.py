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
def _en_alerte():
    """Condition d'alerte (seuils stricts), partagée par alertes() et classement()."""
    return or_(Releve.temperature > Machine.temp_max, Releve.vibration > Machine.vib_max)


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
        with Session(self.moteur) as session, session.begin():
            session.add_all([Machine(**fiche) for fiche in machines.values()])

    def importer_releves(self, releves):
        with Session(self.moteur) as session, session.begin():
            session.add_all([
                Releve(machine_id=machine, horodatage=horodatage.strftime(base.FORMAT_DATE),
                       temperature=temperature, vibration=vibration)
                for machine, horodatage, temperature, vibration in releves
            ])
        return len(releves)

    def moyennes(self):
        requete = (select(Releve.machine_id,
                          func.round(func.avg(Releve.temperature), 1),
                          func.round(func.avg(Releve.vibration), 2))
                   .group_by(Releve.machine_id)
                   .order_by(Releve.machine_id))
        with Session(self.moteur) as session:
            return {machine: (temp, vib) for machine, temp, vib in session.execute(requete)}

    def alertes(self):
        requete = (select(Releve.machine_id, Releve.horodatage)
                   .join(Releve.machine)
                   .where(_en_alerte())
                   .order_by(Releve.horodatage, Releve.machine_id))
        with Session(self.moteur) as session:
            return [(machine, horodatage) for machine, horodatage in session.execute(requete)]

    def releves_de(self, machine_id):
        """On passe par la relation machine.releves : aucune requête écrite à la main."""
        with Session(self.moteur) as session:
            machine = session.get(Machine, machine_id)
            if machine is None:
                raise MachineInconnue(machine_id)
            return [(r.horodatage, r.temperature, r.vibration) for r in machine.releves]

    # --- Étape 7
    def classement(self):
        requete = (select(Machine.id, func.count(Releve.id).label("nombre"))
                   .outerjoin(Releve, and_(Releve.machine_id == Machine.id, _en_alerte()))
                   .group_by(Machine.id)
                   .order_by(func.count(Releve.id).desc(), Machine.id))
        with Session(self.moteur) as session:
            return [(machine, nombre) for machine, nombre in session.execute(requete)]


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
        with self.conn:
            for fiche in machines.values():
                base.ajouter_machine(self.conn, fiche)

    def importer_releves(self, releves):
        with self.conn:
            return base.ajouter_releves(self.conn, releves)

    def moyennes(self):
        return base.moyennes(self.conn)

    def alertes(self):
        return base.alertes(self.conn)

    def releves_de(self, machine_id):
        if base.chercher_machine(self.conn, machine_id) is None:
            raise MachineInconnue(machine_id)
        return base.releves_de(self.conn, machine_id)

    # --- Étape 7
    def classement(self):
        return base.classement(self.conn)


def rapport(depot: Depot) -> str:
    """Le texte du rapport, construit uniquement avec les méthodes de Depot (polymorphisme)."""
    lignes = ["Moyennes par machine :"]
    for machine, (temp, vib) in depot.moyennes().items():
        lignes.append(f"  {machine}  température {temp:5.1f}   vibration {vib:4.2f}")
    alertes = depot.alertes()
    lignes.append(f"Relevés en alerte : {len(alertes)}")
    for machine, horodatage in alertes:
        lignes.append(f"  {horodatage}  {machine}")
    return "\n".join(lignes)