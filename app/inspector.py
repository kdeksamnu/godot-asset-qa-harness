from __future__ import annotations

from pydantic import BaseModel, Field

MAX_TEXTURE_MB = 64.0
MAX_VERTEX_COUNT = 100_000
MAX_EMISSION_STRENGTH = 4.0


class AssetManifest(BaseModel):
    scene_name: str = Field(min_length=1, max_length=200)
    mesh_count: int = Field(ge=0)
    vertex_count: int = Field(ge=0)
    texture_mb: float = Field(ge=0.0)
    shader_uniforms: list[str] = Field(default_factory=list)
    required_uniforms: list[str] = Field(default_factory=list)
    emission_strength: float = 0.0
    roughness: float = 0.5
    notes: str = Field(default="", max_length=1000)


class Defect(BaseModel):
    code: str
    severity: str
    message: str


class InspectionResponse(BaseModel):
    status: str
    defects: list[Defect]
    remediation_text: str
    checked_uniforms: list[str]


def run_asset_inspection(manifest_data: dict | AssetManifest) -> dict:
    """Run deterministic Godot 4 asset checks and generate grounded remediation guidance."""
    manifest = (
        manifest_data
        if isinstance(manifest_data, AssetManifest)
        else AssetManifest.model_validate(manifest_data)
    )

    defects: list[Defect] = []
    remediations: list[str] = []

    present = set(manifest.shader_uniforms)
    missing = sorted(set(manifest.required_uniforms) - present)
    if missing:
        joined = ", ".join(missing)
        defects.append(
            Defect(
                code="MISSING_SHADER_UNIFORM",
                severity="ERROR",
                message=f"Missing required shader uniform(s): {joined}",
            )
        )
        remediations.append(
            f"Declare missing uniform(s) ({joined}) in the .gdshader file and bind default shader_parameter values in the ShaderMaterial."
        )

    if manifest.mesh_count > 0 and manifest.vertex_count == 0:
        defects.append(
            Defect(
                code="EMPTY_MESH_GEOMETRY",
                severity="ERROR",
                message="Scene reports active meshes with 0 vertices.",
            )
        )
        remediations.append(
            "Verify MeshInstance3D resources are assigned valid geometry before exporting the .tscn scene."
        )

    if manifest.vertex_count > MAX_VERTEX_COUNT:
        defects.append(
            Defect(
                code="VERTEX_BUDGET_EXCEEDED",
                severity="ERROR",
                message=f"Vertex count {manifest.vertex_count} exceeds {MAX_VERTEX_COUNT} LOD budget.",
            )
        )
        remediations.append(
            f"Decimate mesh geometry or enable Godot 4 automatic LOD generation to stay under {MAX_VERTEX_COUNT} vertices."
        )

    if manifest.texture_mb > MAX_TEXTURE_MB:
        defects.append(
            Defect(
                code="VRAM_BUDGET_EXCEEDED",
                severity="ERROR",
                message=f"Texture memory {manifest.texture_mb:.1f} MB exceeds {MAX_TEXTURE_MB:.1f} MB budget.",
            )
        )
        remediations.append(
            f"Re-import textures with VRAM Compressed (BPTC/ASTC) and cap resolution to stay within {MAX_TEXTURE_MB:.1f} MB."
        )

    if manifest.emission_strength < 0.0 or manifest.emission_strength > MAX_EMISSION_STRENGTH:
        defects.append(
            Defect(
                code="EMISSION_OUT_OF_RANGE",
                severity="ERROR",
                message=f"Emission strength {manifest.emission_strength} is outside [0.0, {MAX_EMISSION_STRENGTH}].",
            )
        )
        remediations.append(
            f"Clamp emission strength to [0.0, {MAX_EMISSION_STRENGTH}] in ShaderMaterial to prevent HDR bloom blowout."
        )

    if manifest.roughness < 0.0 or manifest.roughness > 1.0:
        defects.append(
            Defect(
                code="ROUGHNESS_OUT_OF_RANGE",
                severity="ERROR",
                message=f"Roughness {manifest.roughness} is outside [0.0, 1.0].",
            )
        )
        remediations.append(
            "Clamp roughness values to [0.0, 1.0] in the material inspector and shader hint_range."
        )

    status = "PASS" if not defects else "FAIL"
    if status == "PASS":
        remediation_text = (
            "PASS: All shader uniform, geometry, material range, and VRAM budget checks succeeded. "
            "No remediation required."
        )
    else:
        remediation_text = "FAIL: " + " ".join(remediations)

    result = InspectionResponse(
        status=status,
        defects=defects,
        remediation_text=remediation_text,
        checked_uniforms=sorted(present | set(manifest.required_uniforms)),
    )
    return result.model_dump()
