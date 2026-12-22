from playwright.sync_api import Locator, Page


class InspectorPage:
    """Page Object Model for the Godot 4 Asset QA Dashboard."""

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")
        self.preset_select: Locator = page.get_by_test_id("preset-select")
        self.run_audit_btn: Locator = page.get_by_test_id("run-audit-btn")
        self.status_badge: Locator = page.get_by_test_id("status-badge")
        self.defect_items: Locator = page.get_by_test_id("defect-item")
        self.remediation_card: Locator = page.get_by_test_id("remediation-card")
        self.error_banner: Locator = page.get_by_test_id("error-banner")

    def open(self) -> None:
        self.page.goto(f"{self.base_url}/", wait_until="networkidle")

    def select_preset(self, preset_name: str) -> None:
        self.preset_select.select_option(preset_name)

    def run_audit(self) -> None:
        self.run_audit_btn.click()
