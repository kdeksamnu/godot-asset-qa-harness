from playwright.sync_api import Locator, Page


class InspectorPage:
    """Page Object Model for the Godot 4 Asset QA Dashboard and WebGL 2 Viewport."""

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")
        self.preset_select: Locator = page.get_by_test_id("preset-select")
        self.run_audit_btn: Locator = page.get_by_test_id("run-audit-btn")
        self.status_badge: Locator = page.get_by_test_id("status-badge")
        self.defect_items: Locator = page.get_by_test_id("defect-item")
        self.remediation_card: Locator = page.get_by_test_id("remediation-card")
        self.error_banner: Locator = page.get_by_test_id("error-banner")
        self.webgl_canvas: Locator = page.get_by_test_id("webgl-canvas")
        self.viewport_status: Locator = page.get_by_test_id("viewport-status")

    def open(self) -> None:
        self.page.goto(f"{self.base_url}/", wait_until="networkidle")
        self.page.wait_for_function("() => Boolean(window.__QA_VIEWPORT__ && window.__QA_VIEWPORT__.ready)")

    def select_preset(self, preset_name: str) -> None:
        self.preset_select.select_option(preset_name)

    def run_audit(self) -> None:
        self.run_audit_btn.click()

    def viewport_info(self) -> dict:
        return self.page.evaluate(
            """() => ({
                backend: window.__QA_VIEWPORT__.backend,
                webglVersion: window.__QA_VIEWPORT__.webglVersion,
                shaderCompiled: window.__QA_VIEWPORT__.shaderCompiled,
                frameCount: window.__QA_VIEWPORT__.getFrameCount(),
                uniforms: window.__QA_VIEWPORT__.getUniforms(),
                bloom: window.__QA_VIEWPORT__.getBloom(),
            })"""
        )

    def sample_center_rgb(self) -> dict:
        return self.page.evaluate("() => window.__QA_VIEWPORT__.sampleCenterRGB()")
