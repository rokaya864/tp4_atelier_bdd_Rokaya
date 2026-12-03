"""Les tables vues comme des classes Python : le modèle SQLAlchemy (ORM)."""
from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """La classe mère de tous les modèles (fourni)."""


class Machine(Base):
    """Une ligne de la table machines (fourni : servez-vous-en comme modèle)."""
    __tablename__ = "machines"

    id: Mapped[str] = mapped_column(primary_key=True)
    nom: Mapped[str]
    atelier: Mapped[str]
    temp_max: Mapped[float]
    vib_max: Mapped[float]
    derniere_revision: Mapped["str | None"]

    releves: Mapped[list["Releve"]] = relationship(back_populates="machine", order_by="Releve.horodatage")

    def __repr__(self) -> str:
        return f"Machine({self.id!r}, {self.nom!r})"


# --- Étape 5 : le modèle Releve -----------------------------------------------------------------
class Releve(Base):
    """Une ligne de la table releves."""
    __tablename__ = "releves"

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[str] = mapped_column(ForeignKey("machines.id"))
    horodatage: Mapped[str]
    temperature: Mapped[float]
    vibration: Mapped[float] = mapped_column(CheckConstraint("vibration >= 0"))

    machine: Mapped[Machine] = relationship(back_populates="releves")
    def __repr__(self) -> str:
        return f"Releve({self.machine_id!r}, {self.horodatage!r}, {self.temperature}, {self.vibration})"


class Intervention(Base):
    """Une ligne de la table interventions."""
    __tablename__ = "interventions"

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[str] = mapped_column(ForeignKey("machines.id"))
    date: Mapped[str]
    technicien: Mapped[str]
    duree_min: Mapped[int] = mapped_column(CheckConstraint("duree_min > 0"))