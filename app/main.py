from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from app.inspector import AssetManifest, InspectionResponse, run_asset_inspection

app = FastAPI(title="Godot 4 Asset QA Assistant", version="0.1.0")

STATIC_DIR = Path(__file__).parent / "static"

PRESETS: dict[str, dict] = {
    "clean_godot_scene": {
        "scene_name": "test_scene.tscn",
        "mesh_count": 2,
        "vertex_count": 4800,
        "texture_mb": 12.5,
        "shader_uniforms": ["u_albedo_tint", "u_emission_strength", "u_roughness"],
        "required_uniforms": ["u_albedo_tint", "u_emission_strength", "u_roughness"],
        "emission_strength": 1.25,
        "roughness": 0.45,
        "notes": "Baseline validated Godot 4 asset.",
    },
    "broken_shader_uniform": {
        "scene_name": "broken_prop.tscn",
        "mesh_count": 1,
        "vertex_count": 3200,
        "texture_mb": 16.0,
        "shader_uniforms": ["u_albedo_tint", "u_roughness"],
        "required_uniforms": ["u_albedo_tint", "u_emission_strength", "u_roughness"],
        "emission_strength": 1.0,
        "roughness": 0.5,
        "notes": "Shader missing emission uniform.",
    },
    "vram_budget_exceeded": {
        "scene_name": "heavy_env.tscn",
        "mesh_count": 4,
        "vertex_count": 42000,
        "texture_mb": 128.0,
        "shader_uniforms": ["u_albedo_tint", "u_emission_strength", "u_roughness"],
        "required_uniforms": ["u_albedo_tint", "u_emission_strength", "u_roughness"],
        "emission_strength": 1.5,
        "roughness": 0.6,
        "notes": "Uncompressed 4K albedo maps.",
    },
}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/presets")
def list_presets() -> dict[str, dict]:
    return PRESETS


@app.post("/api/inspect", response_model=InspectionResponse)
def inspect_asset(manifest: AssetManifest) -> dict:
    return run_asset_inspection(manifest)


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")

from fastapi import Response as _FaviconResponse

@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> _FaviconResponse:
    return _FaviconResponse(status_code=204)
