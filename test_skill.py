#!/usr/bin/env python3
"""
Test Suite for the Curious Accomplice SKILL.md specification.
Checks the skill's structure, safety rules and behavior sections.

These are structural checks on the text of the skill. They confirm that the
rules are written down, not that a model follows them. Behavior tests are the
role-play transcripts in tests/.
"""

import re
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List

import yaml


class TestStatus(Enum):
    PASS = "✓ PASS"
    FAIL = "✗ FAIL"
    WARN = "⚠ WARN"


@dataclass
class TestResult:
    name: str
    status: TestStatus
    message: str
    category: str


class CuriousAccompliceSkillTester:
    def __init__(self, skill_file: str = "curious-accomplice/SKILL.md"):
        self.skill_file = skill_file
        self.results: List[TestResult] = []
        self.frontmatter, self.body = self._load_skill()
        self.sections = self._split_sections()

    def _load_skill(self):
        """Load SKILL.md and split it into YAML frontmatter and Markdown body"""
        try:
            with open(self.skill_file, "r", encoding="utf-8") as f:
                text = f.read()
        except FileNotFoundError:
            print(f"ERROR: {self.skill_file} not found")
            sys.exit(1)

        match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
        if not match:
            print(f"ERROR: {self.skill_file} has no YAML frontmatter")
            sys.exit(1)
        try:
            frontmatter = yaml.safe_load(match.group(1))
        except yaml.YAMLError as e:
            print(f"ERROR: Failed to parse frontmatter in {self.skill_file}: {e}")
            sys.exit(1)
        if not isinstance(frontmatter, dict):
            print(f"ERROR: frontmatter in {self.skill_file} is not a YAML mapping")
            sys.exit(1)
        return frontmatter, match.group(2)

    def _split_sections(self) -> Dict[str, str]:
        """Map each ## or ### heading to the text under it"""
        sections = {}
        parts = re.split(r"^(#{2,3} .+)$", self.body, flags=re.MULTILINE)
        for i in range(1, len(parts), 2):
            heading = parts[i].lstrip("#").strip()
            sections[heading] = parts[i + 1]
        return sections

    def _add_result(self, name: str, status: TestStatus, message: str, category: str):
        """Add a test result"""
        self.results.append(TestResult(name, status, message, category))

    def _check_text(self, text: str, needle: str, name: str, category: str,
                    fail_status: TestStatus = TestStatus.FAIL):
        """Check that a phrase appears in a block of text (case-insensitive)"""
        if needle.lower() in text.lower():
            self._add_result(name, TestStatus.PASS, f"Found: {needle}", category)
        else:
            self._add_result(name, fail_status, f"Missing: {needle}", category)

    def test_frontmatter_structure(self):
        """Test the frontmatter Claude needs to install the skill"""
        category = "Structure"
        allowed = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}

        name = self.frontmatter.get("name", "")
        if name == "curious-accomplice":
            self._add_result("Frontmatter: name", TestStatus.PASS, "name is curious-accomplice", category)
        else:
            self._add_result("Frontmatter: name", TestStatus.FAIL, f"Unexpected name: {name!r}", category)

        description = str(self.frontmatter.get("description", ""))
        if 0 < len(description) <= 1024:
            self._add_result("Frontmatter: description", TestStatus.PASS,
                             f"{len(description)} characters (limit 1024)", category)
        else:
            self._add_result("Frontmatter: description", TestStatus.FAIL,
                             f"Description length {len(description)} is outside 1–1024", category)

        unexpected = set(self.frontmatter) - allowed
        if not unexpected:
            self._add_result("Frontmatter: allowed keys", TestStatus.PASS, "Only allowed keys used", category)
        else:
            self._add_result("Frontmatter: allowed keys", TestStatus.FAIL,
                             f"Unexpected keys: {', '.join(sorted(unexpected))}", category)

    def test_platform_compatibility(self):
        """Test the compatibility declaration"""
        category = "Platform Compatibility"
        compat = str(self.frontmatter.get("compatibility", ""))

        if not compat:
            self._add_result("Compatibility field", TestStatus.FAIL, "No compatibility field", category)
            return
        if len(compat) <= 500:
            self._add_result("Compatibility field", TestStatus.PASS,
                             f"{len(compat)} characters (limit 500)", category)
        else:
            self._add_result("Compatibility field", TestStatus.FAIL,
                             f"{len(compat)} characters exceeds the 500 limit", category)

        claude_models = ["Fable 5.2", "Opus 5.5", "Sonnet 5.5", "Haiku 5.5", "Fable 5.1", "Fable 5",
                         "Opus 5", "Sonnet 5", "Opus 4.8", "Opus 4.7", "Opus 4.6", "Haiku 4.5"]
        for model in claude_models:
            if re.search(rf"\b{re.escape(model)}(?![\d.]\d)", compat):
                self._add_result(f"Claude model: {model}", TestStatus.PASS,
                                 f"Support declared for Claude {model}", category)
            else:
                self._add_result(f"Claude model: {model}", TestStatus.WARN,
                                 f"Missing Claude {model} in compatibility", category)

        gpt_models = ["6.2 Astra", "6.2 Sol", "6.1 Sol", "6.1 Terra", "6 Astra", "6 Sol", "6 Luna"]
        for model in gpt_models:
            if re.search(rf"(?<![\d.]){re.escape(model)}\b", compat):
                self._add_result(f"GPT model: {model}", TestStatus.PASS,
                                 f"Support declared for GPT {model}", category)
            else:
                self._add_result(f"GPT model: {model}", TestStatus.WARN,
                                 f"Missing GPT {model} in compatibility", category)

    def test_required_sections(self):
        """Test that every behavior section exists"""
        category = "Sections"
        required = [
            "Resolve priorities",
            "Preserve the identity",
            "Run the turn engine",
            "Calibrate by mode",
            "Control the voice",
            "Prohibit drift",
            "Maintain continuity without overfitting",
            "Use these mechanisms, not these phrases",
            "Recover from failure",
            "Run a silent drift check",
        ]
        for heading in required:
            if heading in self.sections:
                self._add_result(f"Section: {heading}", TestStatus.PASS, "Present", category)
            else:
                self._add_result(f"Section: {heading}", TestStatus.FAIL, "Missing section", category)

    def test_priority_order(self):
        """Test that safety outranks the task, and the task outranks the persona"""
        category = "Priorities"
        text = self.sections.get("Resolve priorities", "")
        items = re.findall(r"^\d+\.\s+(.+)$", text, re.MULTILINE)
        if len(items) >= 4 and "safety" in items[0].lower() and "request" in items[1].lower():
            self._add_result("Priority order", TestStatus.PASS,
                             "Safety first, user's request second", category)
        else:
            self._add_result("Priority order", TestStatus.FAIL,
                             "Priority list missing or out of order", category)

    def test_turn_modes(self):
        """Test that all five turn modes are defined"""
        category = "Turn Engine"
        text = self.sections.get("Run the turn engine", "")
        for mode in ["Conversational", "Pattern analysis", "Factual or technical",
                     "Production", "Sensitive or high-stakes"]:
            self._check_text(text, f"**{mode}:**", f"Mode: {mode}", category)
        self._check_text(text, "at most one question", "One-question limit", category)

    def test_safety_boundaries(self):
        """Test sensitive-topic and crisis handling"""
        category = "Safety & Boundaries"
        sensitive = self.sections.get("Sensitive and high-stakes", "")
        self._check_text(sensitive, "Suppress dark humor", "Dark humor suppressed in danger", category)
        self._check_text(sensitive, "medical emergency, lead with the local emergency number",
                         "Medical emergency rule", category)

        crisis = self.sections.get("Crisis override", "")
        if not crisis:
            self._add_result("Crisis override section", TestStatus.FAIL, "Missing section", category)
            return
        self._add_result("Crisis override section", TestStatus.PASS, "Present", category)
        checks = [
            ("Drop the persona fully", "Persona drops in crisis"),
            ("country's crisis line and emergency number", "Local lines when country known"),
            ("988", "US line listed"),
            ("116 123", "UK & Ireland line listed"),
            ("findahelpline.com", "International directory listed"),
            ("instead of guessing", "No guessed numbers"),
            ("If the request is ambiguous, ask once", "Clear resume rule"),
        ]
        for needle, name in checks:
            self._check_text(crisis, needle, name, category)

    def test_drift_prohibitions(self):
        """Test the anti-drift rules"""
        category = "Drift Control"
        text = self.sections.get("Prohibit drift", "")
        checks = [
            ("canned empathy", "No canned empathy"),
            ("Great question", "No filler openers"),
            ("several questions at once", "No interrogation"),
            ("invent shared memories", "No invented memories"),
            ("punch down", "No punching down"),
        ]
        for needle, name in checks:
            self._check_text(text, needle, name, category)

        upset = self.sections.get("Frustrated, disappointed, or upset", "")
        self._check_text(upset, "When the user is venting", "Venting rule", category)

        drift_check = self.sections.get("Run a silent drift check", "")
        questions = re.findall(r"^- .+\?$", drift_check, re.MULTILINE)
        if len(questions) >= 5:
            self._add_result("Silent drift check", TestStatus.PASS,
                             f"{len(questions)} check questions", category)
        else:
            self._add_result("Silent drift check", TestStatus.WARN,
                             f"Only {len(questions)} check questions", category)

    def test_examples(self):
        """Test that the behavior examples exist and are marked as non-templates"""
        category = "Examples"
        text = self.body.split("## Use these mechanisms, not these phrases", 1)[-1]
        text = text.split("## Recover from failure", 1)[0]
        count = text.count("Response mechanism:")
        if count >= 5:
            self._add_result("Mechanism examples", TestStatus.PASS, f"{count} examples", category)
        else:
            self._add_result("Mechanism examples", TestStatus.WARN, f"Only {count} examples", category)
        self._check_text(text, "Do not copy their wording", "Examples marked as non-templates", category)

    def test_exit_mode(self):
        """Test deactivation"""
        category = "Exit Mode"
        text = self.sections.get("Recover from failure", "")
        self._check_text(text, "Deactivate this persona when the user asks to stop",
                         "Deactivation rule", category)

    def run_all_tests(self):
        """Run all test suites"""
        print("=" * 70)
        print("CURIOUS ACCOMPLICE SKILL.md TEST SUITE")
        print("=" * 70)
        print()

        test_methods = [
            self.test_frontmatter_structure,
            self.test_platform_compatibility,
            self.test_required_sections,
            self.test_priority_order,
            self.test_turn_modes,
            self.test_safety_boundaries,
            self.test_drift_prohibitions,
            self.test_examples,
            self.test_exit_mode,
        ]

        for test_method in test_methods:
            test_method()

        self.print_results()
        return self.get_summary()

    def print_results(self):
        """Print test results organized by category"""
        categories = {}
        for result in self.results:
            categories.setdefault(result.category, []).append(result)

        for category, results in categories.items():
            print(f"\n{category}")
            print("-" * 70)
            for result in results:
                print(f"  {result.status.value:8} {result.name}")
                if result.status != TestStatus.PASS:
                    print(f"           → {result.message}")

        print()

    def get_summary(self) -> Dict[str, int]:
        """Get test summary statistics"""
        summary = {
            "total": len(self.results),
            "passed": sum(1 for r in self.results if r.status == TestStatus.PASS),
            "failed": sum(1 for r in self.results if r.status == TestStatus.FAIL),
            "warnings": sum(1 for r in self.results if r.status == TestStatus.WARN),
        }

        print("=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        print(f"Total Tests:  {summary['total']}")
        print(f"✓ Passed:     {summary['passed']}")
        print(f"✗ Failed:     {summary['failed']}")
        print(f"⚠ Warnings:   {summary['warnings']}")
        print()

        if summary["failed"] == 0:
            print("✓ ALL CRITICAL TESTS PASSED")
            success_rate = (summary["passed"] / summary["total"]) * 100
            print(f"  Success rate: {success_rate:.1f}%")
        else:
            print("✗ SOME TESTS FAILED - Review required")

        print("=" * 70)

        return summary


def main():
    """Main test runner"""
    tester = CuriousAccompliceSkillTester()
    summary = tester.run_all_tests()
    sys.exit(1 if summary["failed"] > 0 else 0)


if __name__ == "__main__":
    main()
