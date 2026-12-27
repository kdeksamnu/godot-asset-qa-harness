# Godot 4 Asset QA Assistant & SDET Automation Harness

![SDET Quality Gate](https://github.com/kdeksamnu/godot-asset-qa-harness/actions/workflows/sdet-ci.yml/badge.svg)

**Role:** Solo Developer & SDET · **Stack:** Python, `pytest`, Playwright, Three.js, WebGL 2 (GLSL3 / `UnrealBloomPass`), DeepEval, FastAPI, Godot 4 (GDScript/GLSL), GitHub Actions

A three-layer automated verification harness (**31 automated tests**) validating a Godot 4 shader/asset QA assistant and its live Three.js / WebGL 2 viewport with an MLAOS alpha-luminance `UnrealBloomPass` post-processing pipeline. The suite pairs deterministic contract checks, Playwright E2E fault injection, GPU framebuffer pixel verification (`gl.readPixels()`), and grounded AI remediation guardrails inside a merge-blocking GitHub Actions workflow.

## Visual Proof & CI Verification

The harness runs three automated verification layers in sequence: Python unit/contract checks (`pytest`), headless browser GPU rendering checks (Playwright + Three.js / WebGL 2 `UnrealBloomPass` pixel assertions), and LLM response quality checks (`DeepEval`).

| Layer 2: WebGL 2 / Playwright Assertion | Layer 1–3: Full 31-Test CI Run |
| :---: | :---: |
| ![Playwright WebGL 2 UnrealBloomPass render](docs/assets/webgl2_bloom_pass.png) | ![31-test suite passing in GitHub Actions](docs/assets/ci_pytest_pass.png) |
| *Headless Chromium GPU canvas verified via pixel assertions* | *`pytest` + Playwright + `DeepEval` green in CI* |

### Regenerating Screenshots Locally

```bash
# 1. Run the full 31-test suite and emit visual artifacts
pytest -v --screenshot-dir docs/assets

# 2. Verify Playwright WebGL 2 / UnrealBloomPass pixel assertions specifically
pytest tests/test_webgl2_bloom.py -v
# 2. Verify Playwright WebGL 2 / UnrealBloomPass pixel assertions specifically
pytest tests/e2e/ -v
## Verification Architecture

| Layer | Tooling | Scope & Failure Guarantees |
| :--- | :--- | :--- |
| **1. Unit, API & Engine Contracts (10 tests)** | `pytest`, FastAPI `TestClient`, Godot 4 Headless | Validates VRAM (`<= 64 MB`), vertex LOD (`<= 100k`), emission (`[0.0, 4.0]`), roughness (`[0.0, 1.0]`), HTTP `422` schema rejections, and real Godot 4 exported manifests |
| **2. E2E UI, Fault Injection & WebGL 2 GPU QA (9 tests)** | `pytest-playwright` (POM), Three.js (`EffectComposer` + `UnrealBloomPass`), WebGL 2 / SwiftShader | Verifies UI workflows, `page.route` HTTP `500`/network-abort degradation, zero 4xx/console errors, shader uniform sync, alpha-luminance emissive bloom (`threshold=0.85`, defect surge response), and rendered framebuffer shifts from PASS (cyan) to FAIL (crimson) via `gl.readPixels()` |
| **3. AI Guardrails & Evals (12 tests)** | `DeepEval` (Custom `BaseMetric` + optional `GEval` / `FaithfulnessMetric`) | 12-case golden dataset blocking hallucinated shader uniforms (`u_*`), enforcing `PASS:`/`FAIL:` output contracts, and resisting prompt injection in scene names/notes |
| **4. CI Release Gate** | GitHub Actions (`.github/workflows/sdet-ci.yml`) | Boots FastAPI, waits on `/health`, runs all three layers on headless `ubuntu-latest` (Chromium + SwiftShader WebGL 2), and uploads JUnit XML, HTML reports, and failure traces |

## Project Structure

```text
godot-asset-qa-harness/
├── app/                         # FastAPI service (/health, /api/inspect) + Three.js/WebGL 2 MLAOS Bloom UI
├── godot_sample/                # Godot 4 .tscn scene, .gdshader, and headless GDScript validator
├── tests/
│   ├── conftest.py              # Ephemeral uvicorn server + SwiftShader WebGL 2 launch args
│   ├── unit/                    # pytest boundary, Pydantic 422, and Godot manifest integration tests
│   ├── e2e/                     # Playwright POM, fault injection, and WebGL 2 + UnrealBloomPass GPU tests
│   └── evals/                   # 12-case golden dataset + DeepEval deterministic & live-judge suite
└── .github/workflows/           # Merge-blocking SDET Quality Gate workflow
