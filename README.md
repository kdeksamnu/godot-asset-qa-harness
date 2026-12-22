# Godot 4 Asset QA Assistant & SDET Automation Harness

![SDET Quality Gate](https://github.com/kdeksamnu/godot-asset-qa-harness/actions/workflows/sdet-ci.yml/badge.svg)

**Role:** Solo Developer & SDET · **Stack:** Python, `pytest`, Playwright, Three.js, WebGL 2 (GLSL3 / `UnrealBloomPass`), DeepEval, FastAPI, Godot 4 (GDScript/GLSL), GitHub Actions

A three-layer automated verification harness (**31 automated tests**) validating a Godot 4 shader/asset QA assistant and its live Three.js / WebGL 2 viewport with an MLAOS alpha-luminance `UnrealBloomPass` post-processing pipeline. The suite pairs deterministic contract checks, Playwright E2E fault injection, GPU framebuffer pixel verification (`gl.readPixels()`), and grounded AI remediation guardrails inside a merge-blocking GitHub Actions workflow.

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
```

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
playwright install chromium
python -m pytest -v --tracing retain-on-failure --html=reports/local-report.html --self-contained-html
```

### Optional: Export a Fresh Manifest From Godot 4 (Headless)

```bash
godot --headless --path godot_sample --script res://validate_scene.gd
python -m pytest tests/unit/test_godot_manifest.py -v
```

### Optional: Enable Live DeepEval LLM-as-a-Judge Metrics

Deterministic guardrails run free on every commit with zero API keys. To add live `FaithfulnessMetric` and `GEval` checks locally or via GitHub Actions `workflow_dispatch`:

```bash
export OPENAI_API_KEY="your-key"
RUN_LIVE_LLM_EVALS=1 python -m pytest tests/evals -v
```
