import numpy as np

from luna_ai import (
    DepthTerrainHazardModel,
    MissionSiteRanker,
    SystemHealthModel,
)


def test_terrain_model() -> None:
    model = DepthTerrainHazardModel()
    clear = np.ones((64, 64), dtype=float) * 4.0
    hazard = np.ones((64, 64), dtype=float) * 4.0
    hazard[:, 32:] = 0.25
    assert model.predict(clear)["safe_to_drive"]
    assert not model.predict(hazard)["safe_to_drive"]


def test_site_ranker() -> None:
    model = MissionSiteRanker()
    preferred = model.rank([0.9, 0.1, 0.1, 0.1, 0.9, 0.9, 0.9, 0.1])
    review = model.rank([0.1, 0.9, 0.9, 0.9, 0.1, 0.1, 0.1, 0.9])
    assert preferred["score"] > review["score"]


def test_health_model() -> None:
    model = SystemHealthModel()
    safe = model.predict([0.9, 0.9, 0.9, 0.9, 0.9, 0.1])
    unsafe = model.predict([0.1, 0.1, 0.1, 0.1, 0.1, 0.9])
    assert safe["safe_to_operate"]
    assert not unsafe["safe_to_operate"]


if __name__ == "__main__":
    test_terrain_model()
    test_site_ranker()
    test_health_model()
    print("LUNA AI model tests passed.")
