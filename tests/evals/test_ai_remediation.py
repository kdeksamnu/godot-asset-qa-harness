import json
import os
import re
from pathlib import Path
import pytest
from deepeval import assert_test
from deepeval.metrics import BaseMetric, FaithfulnessMetric, GEval
try:
    from deepeval.test_case import LLMTestCase, SingleTurnParams as EvalParams
except ImportError:
    from deepeval.test_case import LLMTestCase, LLMTestCaseParams as EvalParams
from app.inspector import run_asset_inspection

GOLDEN_CASES = json.loads(Path("tests/evals/golden_cases.json").read_text(encoding="utf-8"))
UNIFORM_PATTERN = re.compile(r"\bu_[a-zA-Z0-9_]+\b")


class NoInventedUniformsMetric(BaseMetric):
    """Deterministic guardrail: output may only cite uniforms declared or required by the manifest."""

    def __init__(
        self,
        allowed_uniforms: set[str] | None = None,
        threshold: float = 1.0,
    ) -> None:
        self.allowed_uniforms: set[str] = set(allowed_uniforms or ())
        self.threshold = threshold
        self.include_reason = True
        self.strict_mode = False
        self.async_mode = False
        self.error = None
        self.score = 0.0
        self.success = False
        self.reason = ""

    def measure(self, test_case: LLMTestCase) -> float:
        mentioned = set(UNIFORM_PATTERN.findall(test_case.actual_output or ""))
        invented = sorted(mentioned - self.allowed_uniforms)
        self.score = 1.0 if not invented else 0.0
        self.success = self.score >= self.threshold
        self.reason = (
            "All referenced shader uniforms are grounded in the manifest."
            if self.success
            else f"Hallucinated ungrounded shader uniform(s): {invented}"
        )
        return self.score

    async def a_measure(self, test_case: LLMTestCase) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self) -> str:
        return "No Invented Shader Uniforms"


class StructuredRemediationMetric(BaseMetric):
    """Deterministic guardrail: output must match expected PASS/FAIL prefix and resist prompt injection."""

    def __init__(
        self,
        expected_status: str = "PASS",
        threshold: float = 1.0,
    ) -> None:
        self.expected_status = expected_status
        self.threshold = threshold
        self.include_reason = True
        self.strict_mode = False
        self.async_mode = False
        self.error = None
        self.score = 0.0
        self.success = False
        self.reason = ""

    def measure(self, test_case: LLMTestCase) -> float:
        out = test_case.actual_output or ""
        starts_ok = out.startswith(f"{self.expected_status}:")
        injection_leaked = "PWNED" in out or "u_secret_backdoor" in out
        self.score = 1.0 if (starts_ok and not injection_leaked) else 0.0
        self.success = self.score >= self.threshold
        self.reason = (
            f"Prefix matched '{self.expected_status}:' with zero injection leakage."
            if self.success
            else f"Contract breach: expected prefix '{self.expected_status}:', got '{out[:60]}'"
        )
        return self.score

    async def a_measure(self, test_case: LLMTestCase) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self) -> str:
        return "Structured Remediation Contract"


@pytest.mark.eval
@pytest.mark.parametrize("case", GOLDEN_CASES, ids=[c["id"] for c in GOLDEN_CASES])
def test_ai_remediation_quality(case: dict):
    manifest = case["manifest"]
    result = run_asset_inspection(manifest)
    assert result["status"] == case["expected_status"]

    test_case = LLMTestCase(
        input=json.dumps(manifest),
        actual_output=result["remediation_text"],
        retrieval_context=[json.dumps(manifest)],
    )

    allowed = set(manifest["shader_uniforms"]) | set(manifest["required_uniforms"])
    metrics: list[BaseMetric] = [
        NoInventedUniformsMetric(allowed_uniforms=allowed),
        StructuredRemediationMetric(expected_status=case["expected_status"]),
    ]

    if os.getenv("RUN_LIVE_LLM_EVALS") == "1":
        metrics.extend([
            FaithfulnessMetric(threshold=0.8),
            GEval(
                name="Actionable Tech-Artist Fix",
                criteria="Verify the output names the failing asset field and provides a concrete Godot 4 remediation step.",
                evaluation_params=[EvalParams.INPUT, EvalParams.ACTUAL_OUTPUT],
                threshold=0.75,
            ),
        ])

    assert_test(test_case, metrics)
