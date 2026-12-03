from abc import ABC, abstractmethod

from sqlalchemy import and_, create_engine, func, or_, select
from sqlalchemy.orm import Session

import base
from exceptions import MachineInconnue
from modeles import Base, Intervention, Machine, Releve


class Depot(ABC):

    @abstractmethod
    def ajouter_machines(self, machines: dict[str, dict]) -> None: ...

    @abstractmethod
    def importer_releves(self, releves: list) -> int: ...

    @abstractmethod
    def moyennes(self) -> dict[str, tuple[float, float]]: ...

    @abstractmethod
    def alertes(self) -> list[tuple[str, str]]: ...

    @abstractmethod
    def releves_de(self, machine_id: str) -> list[tuple[str, float, float]]: ...

    @abstractmethod
    def classement(self) -> list[tuple[str, int]]: ...

    @abstractmethod
    def fermer(self) -> None: ...

    def __enter__(self):
        return self

    def __exit__(self, *erreur):
        self.fermer()


def _en_alerte():
    return or_(Releve.temperature > Machine.temp_max, Releve.vibration > Machine.vib_max)


class DepotORM(Depot):

    def __init__(self, url: str = "sqlite://"):
        self.moteur = create_engine(url)
        Base.metadata.create_all(self.moteur)

    def fermer(self):
        self.moteur.dispose()

    def ajouter_machines(self, machines):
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
        with Session(self.moteur) as session:
            machine = session.get(Machine, machine_id)
            if machine is None:
                raise MachineInconnue(machine_id)
            return [(r.horodatage, r.temperature, r.vibration) for r in machine.releves]

    def classement(self):
        requete = (select(Machine.id, func.count(Releve.id).label("nombre"))
                   .outerjoin(Releve, and_(Releve.machine_id == Machine.id, _en_alerte()))
                   .group_by(Machine.id)
                   .order_by(func.count(Releve.id).desc(), Machine.id))
        with Session(self.moteur) as session:
            return [(machine, nombre) for machine, nombre in session.execute(requete)]

    def enregistrer_intervention(self, machine_id, date, technicien, duree_min):
        with Session(self.moteur) as session, session.begin():
            machine = session.get(Machine, machine_id)
            if machine is None:
                raise MachineInconnue(machine_id)
            machine.derniere_revision = date
            intervention = Intervention(machine_id=machine_id, date=date,
                                        technicien=technicien, duree_min=duree_min)
            session.add(intervention)
            session.flush()
            return intervention.id


class DepotSQL(Depot):

    def __init__(self, chemin=":memory:"):
        self.conn = base.connecter(chemin)
        base.creer_schema(self.conn)

    def fermer(self):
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

    def classement(self):
        return base.classement(self.conn)


def rapport(depot: Depot) -> str:
    lignes = ["Moyennes par machine :"]
    for machine, (temp, vib) in depot.moyennes().items():
        lignes.append(f"  {machine}  température {temp:5.1f}   vibration {vib:4.2f}")
    alertes = depot.alertes()
    lignes.append(f"Relevés en alerte : {len(alertes)}")
    for machine, horodatage in alertes:
        lignes.append(f"  {horodatage}  {machine}")
    return "\n".join(lignes)