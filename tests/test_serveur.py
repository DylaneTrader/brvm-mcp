import asyncio

from brvm_mcp import serveur


def test_outils_exposes():
    noms = {t.name for t in asyncio.run(serveur.serveur.list_tools())}
    assert {"derniere_seance", "cours", "performance_risque", "comparer", "fondamentaux",
            "dividendes", "palmares", "correlations", "rechercher_societe"} <= noms


def test_outils_documentes():
    for t in asyncio.run(serveur.serveur.list_tools()):
        assert t.description and len(t.description) > 30, t.name


def test_palmares_separe_hausses_et_baisses(monkeypatch):
    import pandas as pd

    dates = pd.bdate_range("2026-01-05", periods=6)
    pan = pd.DataFrame({
        "A": [100, 101, 102, 103, 104, 110],   # +10 %
        "B": [100, 100, 100, 100, 100, 99],    # -1 %
        "C": [100, 99, 98, 97, 96, 90],        # -10 %
        "D": [100, None, None, None, None, None],  # inchangé
    }, index=dates, dtype=float)
    monkeypatch.setattr(serveur.brvm, "panneau", lambda *a, **k: pan)
    r = serveur.palmares(seances=5, nombre=5)
    assert r["hausses_pct"] == {"A": 10.0}
    assert list(r["baisses_pct"]) == ["C", "B"]
    assert all(v > 0 for v in r["hausses_pct"].values())
    assert all(v < 0 for v in r["baisses_pct"].values())
