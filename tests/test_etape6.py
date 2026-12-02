"""Étape 6 : le patron Dépôt. Les tests qui utilisent la fixture depot tournent sur les DEUX dépôts."""
import pytest

from conftest import ALERTES, MOYENNES, RELEVES_M01
from exceptions import MachineInconnue

RAPPORT = """Moyennes par machine :
  M-01  température  63.6   vibration 3.86
  M-02  température  72.7   vibration 3.73
  M-03  température  49.6   vibration 5.57
  M-04  température  83.9   vibration 3.17
Relevés en alerte : 6
  2026-10-12 09:00  M-02
  2026-10-12 09:00  M-03
  2026-10-12 10:00  M-01
  2026-10-12 10:00  M-02
  2026-10-12 11:00  M-01
  2026-10-12 11:00  M-04"""


def test_depot_abstrait():
    import depots
    with pytest.raises(TypeError):
        depots.Depot()


def test_meme_interface(depot):
    import depots
    assert isinstance(depot, depots.Depot)


def test_moyennes(depot):
    assert depot.moyennes() == MOYENNES


def test_alertes(depot):
    assert depot.alertes() == ALERTES


def test_releves_de(depot):
    assert depot.releves_de("M-01") == RELEVES_M01
    with pytest.raises(MachineInconnue):
        depot.releves_de("M-99")


def test_rapport(depot):
    import depots
    assert depots.rapport(depot) == RAPPORT


def test_programme_principal(monkeypatch, tmp_path, capsys):
    import main
    monkeypatch.setattr(main, "SORTIES", tmp_path)
    assert main.main([]) == 0
    assert main.main(["--orm"]) == 0
    sortie = capsys.readouterr().out
    assert "DepotSQL : 14 relevés importés, 5 lignes rejetées" in sortie
    assert "DepotORM : 14 relevés importés, 5 lignes rejetées" in sortie
    assert (tmp_path / "atelier.db").exists() and (tmp_path / "atelier_orm.db").exists()


@pytest.mark.parametrize("nom", ["DepotSQL", "DepotORM"])
def test_ordre_independant_de_l_insertion(nom, machines, releves):
    import depots
    with getattr(depots, nom)() as depot:
        depot.ajouter_machines(machines)
        depot.importer_releves(list(reversed(releves)))
        assert depot.alertes() == ALERTES
        assert depot.releves_de("M-01") == RELEVES_M01
