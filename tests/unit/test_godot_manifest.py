import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from app.main import app

MANIFEST_PATH = Path("godot_sample/asset_manifest.json")
client = TestClient(app)


@pytest.mark.unit
def test_exported_godot_manifest_passes_api():
    if not MANIFEST_PATH.exists():
        pytest.skip("godot_sample/asset_manifest.json not generated in this environment")

    payload = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    res = client.post("/api/inspect", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "PASS"
    assert body["defects"] == []
    assert set(body["checked_uniforms"]) == {
        "u_albedo_tint",
        "u_emission_strength",
        "u_roughness",
    }
