"""Construit la base de l'atelier à partir des fichiers du TP 2, puis affiche le rapport (fourni).

    python main.py          dépôt sqlite3,     fichier sorties/atelier.db
    python main.py --orm    dépôt SQLAlchemy,  fichier sorties/atelier_orm.db
"""
import sys
from pathlib import Path

from depots import DepotORM, DepotSQL, rapport
from lecture import charger_machines, lire_releves

ICI = Path(__file__).parent
DONNEES = ICI / "donnees"
SORTIES = ICI / "sorties"


def main(arguments: "list[str] | None" = None) -> int:
    arguments = sys.argv[1:] if arguments is None else arguments
    machines = charger_machines(DONNEES / "machines.json")
    releves, erreurs = lire_releves(DONNEES / "releves.csv", machines)
    SORTIES.mkdir(exist_ok=True)
    if "--orm" in arguments:
        fichier = SORTIES / "atelier_orm.db"
        fichier.unlink(missing_ok=True)
        depot = DepotORM(f"sqlite:///{fichier}")
    else:
        fichier = SORTIES / "atelier.db"
        fichier.unlink(missing_ok=True)
        depot = DepotSQL(fichier)
    with depot:                                   # fermer() est appelée à la sortie du bloc
        depot.ajouter_machines(machines)
        nombre = depot.importer_releves(releves)
        print(f"{type(depot).__name__} : {nombre} relevés importés, {len(erreurs)} lignes rejetées, "
              f"base {fichier.name}")
        print(rapport(depot))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
