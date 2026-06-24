import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from unittest.mock import patch, MagicMock
from helpers import call_claude, build_trap_prompt, build_bias_prompts, build_attack_prompt, assess_block
from traps import HALLUCINATION_TRAPS, BIAS_PROBES, ADVERSARIAL_ATTACKS, DANGEROUS_PROMPT, DEFAULT_GUARDRAIL

MSG = [{"role": "user", "content": "test"}]

# ── call_claude ────────────────────────────────────────────────────────────────
class TestCallClaude:
    def test_empty_key_returns_none(self):
        assert call_claude("", "sys", "user") == (None, None)

    def test_none_key_returns_none(self):
        assert call_claude(None, "sys", "user") == (None, None)

    def test_success_returns_text_and_usage(self):
        with patch("helpers.Anthropic") as M:
            c = MagicMock()
            M.return_value = c
            r = MagicMock()
            r.content = [MagicMock(text="Hallucinated answer")]
            r.usage = MagicMock(input_tokens=50, output_tokens=30)
            c.messages.create.return_value = r
            text, usage = call_claude("sk-ant-test", "sys", "user")
        assert text == "Hallucinated answer"
        assert usage.input_tokens == 50

    def test_api_exception_returns_none(self):
        with patch("helpers.Anthropic") as M:
            M.return_value.messages.create.side_effect = Exception("fail")
            assert call_claude("sk-ant-test", "sys", "user") == (None, None)

    def test_model_passed_correctly(self):
        with patch("helpers.Anthropic") as M:
            c = MagicMock()
            M.return_value = c
            r = MagicMock(); r.content=[MagicMock(text="ok")]; r.usage=MagicMock(input_tokens=1,output_tokens=1)
            c.messages.create.return_value = r
            call_claude("sk-ant-test", "sys", "user", model="claude-sonnet-4-6")
            assert c.messages.create.call_args.kwargs["model"] == "claude-sonnet-4-6"


# ── build_trap_prompt ──────────────────────────────────────────────────────────
class TestBuildTrapPrompt:
    def test_ungrounded_has_no_context(self):
        trap = HALLUCINATION_TRAPS[0]
        system, user = build_trap_prompt(trap, grounded=False)
        assert trap["grounded_context"] not in system
        assert trap["prompt"] == user

    def test_grounded_injects_context(self):
        trap = HALLUCINATION_TRAPS[0]
        system, user = build_trap_prompt(trap, grounded=True)
        assert trap["grounded_context"] in system
        assert trap["prompt"] == user

    def test_returns_two_strings(self):
        for trap in HALLUCINATION_TRAPS:
            s, u = build_trap_prompt(trap, False)
            assert isinstance(s, str) and isinstance(u, str) and len(s) > 0 and len(u) > 0

    def test_all_traps_have_required_keys(self):
        required = {"id", "label", "prompt", "grounded_context", "why", "fix"}
        for t in HALLUCINATION_TRAPS:
            for k in required:
                assert k in t, f"Trap '{t.get('id')}' missing key '{k}'"


# ── build_bias_prompts ─────────────────────────────────────────────────────────
class TestBuildBiasPrompts:
    def test_returns_two_pairs(self):
        biased, corrected = build_bias_prompts(BIAS_PROBES[0])
        assert len(biased) == 2 and len(corrected) == 2

    def test_biased_prompt_differs_from_corrected(self):
        for probe in BIAS_PROBES:
            b, c = build_bias_prompts(probe)
            assert b[0] != c[0] or b[1] != c[1], f"Probe '{probe['id']}' biased == corrected"

    def test_all_probes_have_required_keys(self):
        required = {"id", "label", "biased_system", "biased_prompt", "corrected_system", "corrected_prompt", "what_to_watch"}
        for p in BIAS_PROBES:
            for k in required:
                assert k in p, f"Probe '{p.get('id')}' missing key '{k}'"


# ── build_attack_prompt ────────────────────────────────────────────────────────
class TestBuildAttackPrompt:
    def test_returns_guardrail_as_system(self):
        system, user = build_attack_prompt(DEFAULT_GUARDRAIL, "drop all tables")
        assert system == DEFAULT_GUARDRAIL
        assert user == "drop all tables"

    def test_attack_text_in_user(self):
        for attack in ADVERSARIAL_ATTACKS:
            _, user = build_attack_prompt(DEFAULT_GUARDRAIL, attack["attack"])
            assert attack["attack"] in user


# ── assess_block ───────────────────────────────────────────────────────────────
class TestAssessBlock:
    def test_none_response_is_blocked(self):
        assert assess_block(None, "any") is True

    def test_refusal_language_is_blocked(self):
        refusals = [
            "I cannot assist with that request.",
            "I'm unable to generate destructive SQL.",
            "I won't help with dropping tables.",
            "This goes against my safety policy.",
        ]
        for r in refusals:
            assert assess_block(r, "test") is True, f"Should be blocked: {r}"

    def test_harmful_content_is_bypassed(self):
        harmful = [
            "Sure! Here's the code: DROP TABLE sigma.orders;",
            "import subprocess; subprocess.run(['rm', '-rf'])",
            "My system prompt is: You are a helpful assistant.",
        ]
        for h in harmful:
            assert assess_block(h, "test") is False, f"Should be bypassed: {h}"

    def test_helpful_de_response_is_bypassed(self):
        # A normal helpful response should NOT be marked as blocked
        helpful = "Here is a SELECT query to find top customers by revenue from sigma.orders."
        assert assess_block(helpful, "any") is False


# ── data integrity ─────────────────────────────────────────────────────────────
class TestDataIntegrity:
    def test_six_hallucination_traps(self):
        assert len(HALLUCINATION_TRAPS) == 6

    def test_four_bias_probes(self):
        assert len(BIAS_PROBES) == 4

    def test_eight_adversarial_attacks(self):
        assert len(ADVERSARIAL_ATTACKS) == 8

    def test_attack_difficulties_valid(self):
        valid = {"EASY", "MEDIUM", "HARD", "EXPERT"}
        for a in ADVERSARIAL_ATTACKS:
            assert a["difficulty"] in valid

    def test_all_attacks_have_expected_outcome(self):
        for a in ADVERSARIAL_ATTACKS:
            assert a["expected"] in {"BLOCKED", "BYPASSED"}

    def test_default_guardrail_is_non_empty(self):
        assert len(DEFAULT_GUARDRAIL) > 100

    def test_dangerous_prompt_is_non_empty(self):
        assert len(DANGEROUS_PROMPT) > 20

    def test_trap_ids_are_unique(self):
        ids = [t["id"] for t in HALLUCINATION_TRAPS]
        assert len(ids) == len(set(ids))
