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
    page.route("**/api/inspect", lambda route: route.abort("failed"))

    ui = InspectorPage(page, live_server_url)
    ui.open()
    ui.select_preset("clean_godot_scene")
    ui.run_audit()

    expect(ui.error_banner).to_be_visible()
    expect(ui.error_banner).to_contain_text("Audit service unavailable")
