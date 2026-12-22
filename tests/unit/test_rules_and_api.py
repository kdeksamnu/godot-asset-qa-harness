import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _valid_payload(**overrides) -> dict:
    base = {
        "scene_name": "prop.tscn",
        "mesh_count": 1,
        "vertex_count": 2400,
        "texture_mb": 10.0,
        "shader_uniforms": ["u_albedo_tint", "u_emission_strength", "u_roughness"],
        "required_uniforms": ["u_albedo_tint", "u_emission_strength", "u_roughness"],
        "emission_strength": 1.0,
        "roughness": 0.5,
        "notes": "",
    }
    base.update(overrides)
    return base


@pytest.mark.unit
def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


@pytest.mark.unit
def test_clean_manifest_passes():
    res = client.post("/api/inspect", json=_valid_payload())
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "PASS"
    assert body["defects"] == []


@pytest.mark.unit
@pytest.mark.parametrize(
    ("overrides", "expected_code"),
    [
        ({"shader_uniforms": ["u_albedo_tint"]}, "MISSING_SHADER_UNIFORM"),
        ({"mesh_count": 2, "vertex_count": 0}, "EMPTY_MESH_GEOMETRY"),
        ({"vertex_count": 100_001}, "VERTEX_BUDGET_EXCEEDED"),
        ({"texture_mb": 64.1}, "VRAM_BUDGET_EXCEEDED"),
        ({"emission_strength": 4.1}, "EMISSION_OUT_OF_RANGE"),
        ({"roughness": -0.05}, "ROUGHNESS_OUT_OF_RANGE"),
    ],
)
def test_boundary_defects_trigger_fail(overrides: dict, expected_code: str):
    res = client.post("/api/inspect", json=_valid_payload(**overrides))
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "FAIL"
    assert expected_code in {d["code"] for d in body["defects"]}


@pytest.mark.unit
def test_negative_vertex_count_rejected_with_422():
    res = client.post("/api/inspect", json=_valid_payload(vertex_count=-1))
    assert res.status_code == 422
