import pytest
from playwright.sync_api import Page, expect
from tests.e2e.pages.inspector_page import InspectorPage


@pytest.mark.e2e
def test_clean_scene_passes_qa_gate(page: Page, live_server_url: str):
    ui = InspectorPage(page, live_server_url)
    ui.open()
    ui.select_preset("clean_godot_scene")
    ui.run_audit()

    expect(ui.status_badge).to_have_text("PASS")
    expect(ui.defect_items).to_have_count(0)
    expect(ui.error_banner).to_be_hidden()


@pytest.mark.e2e
def test_missing_shader_uniform_surfaces_remediation(page: Page, live_server_url: str):
    ui = InspectorPage(page, live_server_url)
    ui.open()
    ui.select_preset("broken_shader_uniform")
    ui.run_audit()

    expect(ui.status_badge).to_have_text("FAIL")
    expect(ui.defect_items).to_have_count(1)
    expect(ui.remediation_card).to_contain_text("u_emission_strength")


@pytest.mark.e2e
def test_vram_budget_exceeded_lists_defect(page: Page, live_server_url: str):
    ui = InspectorPage(page, live_server_url)
    ui.open()
    ui.select_preset("vram_budget_exceeded")
    ui.run_audit()

    expect(ui.status_badge).to_have_text("FAIL")
    expect(ui.defect_items.first).to_contain_text("VRAM_BUDGET_EXCEEDED")


@pytest.mark.e2e
def test_backend_500_shows_graceful_error_banner(page: Page, live_server_url: str):
    """Fault injection: verify UI degrades cleanly on HTTP 500."""
    page.route("**/api/inspect", lambda route: route.fulfill(status=500, body="Internal Error"))

    ui = InspectorPage(page, live_server_url)
    ui.open()
    ui.select_preset("clean_godot_scene")
    ui.run_audit()

    expect(ui.error_banner).to_be_visible()
    expect(ui.error_banner).to_contain_text("Audit service unavailable")


@pytest.mark.e2e
def test_backend_network_abort_shows_error_banner(page: Page, live_server_url: str):
    """Fault injection: verify UI handles dropped network connections."""
    page.route("**/api/inspect", lambda route: route.abort("internetdisconnected"))

    ui = InspectorPage(page, live_server_url)
    ui.open()
    ui.select_preset("clean_godot_scene")
    ui.run_audit()

    expect(ui.error_banner).to_be_visible()
    expect(ui.error_banner).to_contain_text("Audit service unavailable")


@pytest.mark.e2e
def test_webgl2_threejs_viewport_initializes_without_errors(page: Page, live_server_url: str):
    """Verify WebGL 2 context, shader compilation, active pixels, and zero console/page errors."""
    page_errors: list[str] = []
    console_errors: list[str] = []
    failed_responses: list[str] = []
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.on("response", lambda res: failed_responses.append(f"{res.status} {res.url}") if res.status >= 400 else None)

    ui = InspectorPage(page, live_server_url)
    ui.open()

    expect(ui.webgl_canvas).to_be_visible()
    expect(ui.viewport_status).to_contain_text("WebGL 2")

    info = ui.viewport_info()
    assert info["webglVersion"] == 2
    assert info["shaderCompiled"] is True
    assert info["frameCount"] >= 1
    assert info["backend"] in {"three-webgl2-bloom", "three-webgl2", "native-webgl2-bloom", "native-webgl2"}

    pixels = ui.sample_center_rgb()
    assert pixels["activePixels"] > 500
    assert page_errors == []
    assert failed_responses == []
    assert console_errors == []


@pytest.mark.e2e
def test_webgl2_shader_transitions_from_pass_cyan_to_fail_crimson(page: Page, live_server_url: str):
    """Verify rendered GPU pixels shift from cyan (PASS) to crimson (FAIL) on shader defects."""
    ui = InspectorPage(page, live_server_url)
    ui.open()

    ui.select_preset("clean_godot_scene")
    ui.run_audit()
    expect(ui.status_badge).to_have_text("PASS")
    pass_rgb = ui.sample_center_rgb()
    assert pass_rgb["activePixels"] > 500
    assert pass_rgb["meanB"] > pass_rgb["meanR"]

    ui.select_preset("broken_shader_uniform")
    ui.run_audit()
    expect(ui.status_badge).to_have_text("FAIL")
    expect(ui.viewport_status).to_contain_text("DEFECT_ALERT")
    fail_rgb = ui.sample_center_rgb()
    assert fail_rgb["activePixels"] > 500
    assert fail_rgb["meanR"] > fail_rgb["meanB"]


@pytest.mark.e2e
def test_webgl2_uniforms_sync_with_inspected_manifest(page: Page, live_server_url: str):
    """Verify live Three.js/WebGL 2 uniforms mirror inspected Godot asset parameters."""
    ui = InspectorPage(page, live_server_url)
    ui.open()

    ui.select_preset("vram_budget_exceeded")
    ui.run_audit()
    expect(ui.status_badge).to_have_text("FAIL")

    uniforms = ui.viewport_info()["uniforms"]
    assert uniforms["u_emission_strength"] == pytest.approx(1.5)
    assert uniforms["u_roughness"] == pytest.approx(0.6)
    assert uniforms["u_defect_mode"] == pytest.approx(1.0)


@pytest.mark.e2e
def test_webgl2_mlaos_bloom_pipeline_active_and_responsive(page: Page, live_server_url: str):
    """Verify MLAOS UnrealBloomPass (0.85 threshold) initializes and surges on defect emission."""
    ui = InspectorPage(page, live_server_url)
    ui.open()

    ui.select_preset("clean_godot_scene")
    ui.run_audit()
    expect(ui.status_badge).to_have_text("PASS")
    clean_bloom = ui.viewport_info()["bloom"]
    assert clean_bloom["enabled"] is True
    assert clean_bloom["threshold"] == pytest.approx(0.85)
    assert clean_bloom["radius"] == pytest.approx(0.45)
    assert clean_bloom["strength"] > 0.0

    ui.select_preset("vram_budget_exceeded")
    ui.run_audit()
    expect(ui.status_badge).to_have_text("FAIL")
    expect(ui.viewport_status).to_contain_text("Bloom: ON")
    defect_bloom = ui.viewport_info()["bloom"]
    assert defect_bloom["strength"] > clean_bloom["strength"]
