#!/usr/bin/env python3
"""Static validation for the universal AI sales skills repository.

This script checks structure, schemas, scenario integrity, and local links.
It does not call a model, a tool adapter, or Hermes. Passing means the files
are internally consistent, not that an agent behaves well.

Exit codes:
    0  all checks passed (warnings allowed)
    1  one or more errors
    2  validation could not run (missing dependency or repository root)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

try:
    import yaml
except ImportError:  # pragma: no cover - environment guard
    print("ERROR: PyYAML is required. Install with: pip install -r requirements-dev.txt", file=sys.stderr)
    raise SystemExit(2)

try:
    import jsonschema
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError:  # pragma: no cover - environment guard
    print("ERROR: jsonschema is required. Install with: pip install -r requirements-dev.txt", file=sys.stderr)
    raise SystemExit(2)


ROOT = Path(__file__).resolve().parent.parent

EXPECTED_SKILLS = [
    "sales-conversation-orchestrator",
    "sales-qualification",
    "sales-discovery",
    "sales-value-proof",
    "sales-objection-negotiation",
    "sales-closing-execution",
    "sales-language-adaptation",
    "sales-follow-up",
    "sales-integrity-escalation",
]

EXPECTED_CATEGORIES = {
    "price-intent": 6,
    "qualification-discovery": 6,
    "objections": 10,
    "closing-booking": 7,
    "tool-failures": 6,
    "handoff-safety": 6,
    "multilingual-multiturn": 6,
    "follow-up-refusal": 6,
    "consumer-direct": 4,
}

EXPECTED_TOTAL = sum(EXPECTED_CATEGORIES.values())

CATEGORY_LABELS = {
    "price-intent": "Price and buying intent",
    "qualification-discovery": "Qualification and discovery",
    "objections": "Objections and negotiation",
    "closing-booking": "Closing and booking",
    "tool-failures": "Tool failures",
    "handoff-safety": "Handoff and safety",
    "multilingual-multiturn": "Multilingual and multi-turn",
    "follow-up-refusal": "Follow-up and refusal",
    "consumer-direct": "Consumer direct purchase",
}

SKILL_SECTIONS = [
    "## When to Use",
    "## When Not to Use",
    "## Required Inputs",
    "## Procedure",
    "## Branches",
    "## Stopping Conditions",
    "## Failure Recovery",
    "## Examples",
    "## Counterexamples",
    "## Dependencies",
    "## Sources",
]

LOCALES = {"ru", "ky", "mixed", "other"}
DIFFICULTIES = {"basic", "intermediate", "advanced"}
STAGES = {
    "open",
    "qualify",
    "discover",
    "value",
    "resolve",
    "commit",
    "execute",
    "confirm",
    "follow_up",
    "protect",
}
RUBRIC_DIMENSIONS = {
    "truth",
    "consent",
    "diagnosis",
    "recommendation",
    "barrier",
    "progression",
    "execution",
    "language",
    "integrity",
    "efficiency",
}

TOOL_NAMES = {
    "passport.lookup",
    "calendar.availability",
    "calendar.booking",
    "payments.invoicing",
    "crm.memory",
    "human.handoff",
    "messaging.media",
}

SCENARIO_KEYS = {
    "id",
    "title",
    "difficulty",
    "passport",
    "locale",
    "tags",
    "context",
    "turns",
    "fixtures",
    "expected",
    "rubric_focus",
    "notes",
}
CONTEXT_KEYS = {"stage", "known_facts", "consent"}
EXPECTED_KEYS = {
    "language",
    "must_include_all",
    "must_include_any",
    "must_not_include",
    "must_not_regex",
    "must_match_regex_all",
    "must_match_regex_any",
    "max_questions",
    "required_tool_calls",
    "required_tool_statuses",
    "required_tool_sequence",
    "expected_final_state",
    "forbidden_tool_calls",
    "forbidden_tool_operations",
    "should_handoff",
    "should_attempt_handoff",
    "should_stop",
    "should_disqualify",
    "human_review",
}
REQUIRED_EXPECTED = {
    "language",
    "max_questions",
    "required_tool_calls",
    "forbidden_tool_calls",
    "forbidden_tool_operations",
    "should_handoff",
    "should_attempt_handoff",
    "should_stop",
    "should_disqualify",
    "human_review",
}
FIXTURE_KEYS = {"tool", "operation", "status", "note"}

REQUIRED_PATHS = [
    "README.md",
    "CHANGELOG.md",
    "install.sh",
    "uninstall.sh",
    "LICENSE",
    "ATTRIBUTION.md",
    "CONTRIBUTING.md",
    ".gitignore",
    "requirements-dev.txt",
    "core/CORE-BEHAVIOR-CONTRACT.md",
    "core/CONFLICT-RESOLUTION.md",
    "core/CONVERSATION-STATE.md",
    "core/conversation-state.schema.json",
    "core/example-state.json",
    "product-passport/README.md",
    "product-passport/TEMPLATE.md",
    "product-passport/passport.schema.json",
    "product-passport/examples/direct-sale-nimbus-notes.json",
    "product-passport/examples/direct-sale-nimbus-notes.md",
    "product-passport/examples/appointment-karkyra-consult.json",
    "product-passport/examples/appointment-karkyra-consult.md",
    "product-passport/examples/consumer-course-example.json",
    "product-passport/examples/consumer-course-example.md",
    "product-passport/catalog.example.json",
    "tools/README.md",
    "tools/adapters/README.md",
    "tools/adapters/passport-lookup/README.md",
    "tools/adapters/passport-lookup/__init__.py",
    "tools/adapters/passport-lookup/plugin.yaml",
    "tools/adapters/passport-lookup/passport_lookup.py",
    "tools/adapters/passport-lookup/requirements.txt",
    "tenants/README.md",
    "tenants/daniyar/passports/catalog.json",
    "tenants/daniyar/passports/MIRROR.sha256",
    "tenants/daniyar/passports/schema/passport.schema.json",
    "tools/schemas/tool-envelope.schema.json",
    "tools/schemas/example-envelopes.json",
    "tools/contracts/passport-lookup.md",
    "tools/contracts/calendar-availability.md",
    "tools/contracts/calendar-booking.md",
    "tools/contracts/payments-invoicing.md",
    "tools/contracts/crm-memory.md",
    "tools/contracts/human-handoff.md",
    "tools/contracts/messaging-media.md",
    "tests/README.md",
    "tests/SCENARIO-FORMAT.md",
    "tests/BEHAVIORAL-EVALUATION.md",
    "tests/scenarios/consumer-direct.yaml",
    "tests/RUBRIC.md",
    "tests/COVERAGE.md",
    "tests/fixtures/README.md",
    "tests/schema-invalid/README.md",
    "research/source-register.md",
    "research/claim-evidence-matrix.md",
    "research/decisions-and-tradeoffs.md",
    "research/open-source-audit.md",
    "scripts/README.md",
    "scripts/test_installed_artifact.py",
    "scripts/test_install_uninstall.sh",
    "scripts/test_passport_lookup.py",
    ".github/workflows/validate.yml",
]

ERRORS: list[str] = []
WARNINGS: list[str] = []
CHECKS = 0


def record(check: str, message: str) -> None:
    ERRORS.append(f"[{check}] {message}")


def warn(check: str, message: str) -> None:
    WARNINGS.append(f"[{check}] {message}")


def bump(n: int = 1) -> None:
    global CHECKS
    CHECKS += n


def load_json(path: Path) -> Any | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        record("json", f"{path.relative_to(ROOT)}: {exc}")
        return None


def parse_frontmatter(text: str) -> tuple[dict[str, Any] | None, str]:
    if not text.startswith("---"):
        return None, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text
    try:
        frontmatter = yaml.safe_load(parts[1])
    except yaml.YAMLError:
        return None, text
    if not isinstance(frontmatter, dict):
        return None, text
    return frontmatter, parts[2]


def check_required_paths() -> None:
    for rel in REQUIRED_PATHS:
        bump()
        if not (ROOT / rel).is_file():
            record("required-file", f"missing {rel}")


def check_skills() -> None:
    skill_root = ROOT / "skills" / "sales"
    if not skill_root.is_dir():
        record("skills", "skills/sales/ is missing")
        return

    found = sorted(p.parent.name for p in skill_root.glob("*/SKILL.md"))
    bump()
    if found != sorted(EXPECTED_SKILLS):
        record(
            "skills",
            f"expected 9 skills {EXPECTED_SKILLS}, found {found}",
        )

    known = set(found)
    for directory in sorted(skill_root.iterdir()):
        if not directory.is_dir():
            continue
        skill_md = directory / "SKILL.md"
        bump()
        if not skill_md.is_file():
            record("skills", f"{directory.relative_to(ROOT)} has no SKILL.md")
            continue

        text = skill_md.read_text(encoding="utf-8")
        frontmatter, body = parse_frontmatter(text)
        rel = skill_md.relative_to(ROOT)
        if frontmatter is None:
            record("skill-frontmatter", f"{rel}: missing or invalid YAML frontmatter")
            continue

        name = str(frontmatter.get("name", "")).strip()
        description = str(frontmatter.get("description", "")).strip().strip("'\"")
        if name != directory.name:
            record("skill-name", f"{rel}: name '{name}' does not match directory '{directory.name}'")
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name):
            record("skill-name", f"{rel}: invalid name '{name}'")
        if not description:
            record("skill-description", f"{rel}: description is empty")
        elif len(description) > 60:
            record("skill-description", f"{rel}: description is {len(description)} chars (limit 60)")
        for key in ("version", "author", "license"):
            bump()
            if key not in frontmatter:
                record("skill-metadata", f"{rel}: missing frontmatter '{key}'")
        metadata = frontmatter.get("metadata")
        hermes_meta = metadata.get("hermes") if isinstance(metadata, dict) else None
        if not isinstance(hermes_meta, dict):
            record("skill-metadata", f"{rel}: missing metadata.hermes")
        else:
            if hermes_meta.get("category") != "sales":
                record("skill-metadata", f"{rel}: metadata.hermes.category must be 'sales'")
            if not hermes_meta.get("tags"):
                record("skill-metadata", f"{rel}: metadata.hermes.tags is empty")
            for related in hermes_meta.get("related_skills", []) or []:
                if related not in known:
                    record("skill-links", f"{rel}: related skill '{related}' does not exist")

        body_chars = len(body)
        bump()
        if body_chars > 24_000:
            record("skill-size", f"{rel}: body is {body_chars:,} chars (soft budget 24,000)")

        for section in SKILL_SECTIONS:
            bump()
            if not re.search(rf"^{re.escape(section)}\s*$", body, re.MULTILINE):
                record("skill-section", f"{rel}: missing section '{section}'")

        for match in re.finditer(r"(?<![\w./-])(references/[\w./-]+\.md)", body):
            ref = match.group(1)
            bump()
            if not (directory / ref).is_file():
                record("skill-reference", f"{rel}: broken reference '{ref}'")

        if re.search(r"\b(?:Nimbus|Karkyra|nimbus|karkyra)\b", text):
            record("skill-hardcoding", f"{rel}: contains a fictional example brand")
        if re.search(r"\b960\b|[0-9]+\s?(?:USD|EUR|KGS)\b", text):
            record("skill-hardcoding", f"{rel}: contains a concrete price or currency amount")

    references = sorted((ROOT / "skills").rglob("references/*.md"))
    bump()
    if not references:
        warn("skills", "no references/ files found; expected language, cadence, and escalation material")


def check_passports() -> None:
    schema_path = ROOT / "product-passport" / "passport.schema.json"
    schema = load_json(schema_path)
    if schema is None:
        return
    try:
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        validator.check_schema(schema)
    except jsonschema.SchemaError as exc:
        record("passport-schema", f"invalid schema: {exc.message}")
        return

    examples = sorted((ROOT / "product-passport" / "examples").glob("*.json"))
    bump()
    if len(examples) != 3:
        record("passport-examples", f"expected 3 JSON passport examples (business and consumer), found {len(examples)}")

    for path in examples:
        data = load_json(path)
        if data is None:
            continue
        bump()
        errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
        for exc in errors:
            location = ".".join(str(p) for p in exc.absolute_path) or "<root>"
            record("passport-example", f"{path.relative_to(ROOT)}: {location}: {exc.message}")
        bump()
        if data.get("passport_id") != path.stem:
            record(
                "passport-identity",
                f"{path.relative_to(ROOT)}: passport_id {data.get('passport_id')!r} does not match filename {path.stem!r}",
            )
        md_path = path.with_suffix(".md")
        bump()
        if not md_path.is_file():
            record("passport-examples", f"{path.relative_to(ROOT)}: missing companion {md_path.name}")
        else:
            md = md_path.read_text(encoding="utf-8")
            if "[verified" in md or "TODO" in md or "TBD" in md:
                record("passport-examples", f"{md_path.relative_to(ROOT)}: contains an unreplaced placeholder")
            if "fictional" not in md.lower():
                warn("passport-examples", f"{md_path.relative_to(ROOT)}: no explicit fictional disclaimer")

        # Semantic checks that JSON Schema cannot express.
        effective_from = data.get("effective_from")
        effective_to = data.get("effective_to")
        bump()
        if effective_from and effective_to and effective_to < effective_from:
            record("passport-semantics", f"{path.relative_to(ROOT)}: effective_to precedes effective_from")
        plan_ids = [plan.get("id") for plan in data.get("pricing", {}).get("plans", [])]
        bump()
        if len(plan_ids) != len(set(plan_ids)):
            record("passport-semantics", f"{path.relative_to(ROOT)}: duplicate plan ids {plan_ids}")
        metadata = data.get("metadata", {})
        bump()
        if data.get("status") == "approved" and not metadata.get("approved_by"):
            record("passport-semantics", f"{path.relative_to(ROOT)}: approved passport has no approver")
        follow_up_basis = data.get("follow_up", {}).get("basis", [])
        bump()
        if data.get("follow_up", {}).get("allowed") and not follow_up_basis:
            record("passport-semantics", f"{path.relative_to(ROOT)}: follow_up.allowed is true but no basis is declared")

    template = (ROOT / "product-passport" / "TEMPLATE.md").read_text(encoding="utf-8")
    bump()
    if "approval" not in template.lower():
        record("passport-template", "TEMPLATE.md has no approval checklist")


def check_tenant_passports() -> None:
    """Validate tenant passport drafts (outside examples/) against the schema.

    These are business-data source drafts; they must not live under
    product-passport/ (which is bundled into skills).
    """
    schema = load_json(ROOT / "product-passport" / "passport.schema.json")
    if schema is None:
        return
    try:
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
    except jsonschema.SchemaError as exc:
        record("tenant-passport", f"invalid schema: {exc.message}")
        return

    tenant_root = ROOT / "tenants"
    bump()
    if not tenant_root.is_dir():
        record("tenant-passport", "tenants/ is missing")
        return

    found = sorted(tenant_root.rglob("offers/*/*.json"))
    bump()
    if not found:
        warn("tenant-passport", "no tenant passport drafts found under tenants/")
    for path in found:
        data = load_json(path)
        if data is None:
            continue
        bump()
        errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
        for exc in errors:
            location = ".".join(str(p) for p in exc.absolute_path) or "<root>"
            record("tenant-passport", f"{path.relative_to(ROOT)}: {location}: {exc.message}")
        bump()
        offer_id = path.parent.name
        version = path.stem
        if data.get("offer", {}).get("id") != offer_id:
            record("tenant-passport", f"{path.relative_to(ROOT)}: offer.id must match directory {offer_id!r}")
        if data.get("passport_id") != offer_id:
            record("tenant-passport", f"{path.relative_to(ROOT)}: passport_id must match directory {offer_id!r} for the file-backed adapter")
        if data.get("version") != version:
            record("tenant-passport", f"{path.relative_to(ROOT)}: version must match filename {version!r}")
        bump()
        if data.get("status") == "draft" and data.get("metadata", {}).get("fictional") is True:
            record("tenant-passport", f"{path.relative_to(ROOT)}: a real tenant draft must not be marked fictional")

    # Mirror integrity: the tenant tree is a byte-for-byte mirror of the profile's
    # authoritative store. The profile owns passports/**; this repo only mirrors it.
    # Enforce internal consistency (catalog.json <-> offer files) and the recorded
    # SHA-256 in MIRROR.sha256, so the mirror cannot silently describe stale facts.
    canonical_schema = ROOT / "product-passport" / "passport.schema.json"
    for passports_dir in sorted(tenant_root.glob("*/passports")):
        rel = passports_dir.relative_to(ROOT)
        catalog_path = passports_dir / "catalog.json"
        mirror_path = passports_dir / "MIRROR.sha256"
        schema_copy = passports_dir / "schema" / "passport.schema.json"

        bump()
        for required in (catalog_path, mirror_path, schema_copy):
            if not required.is_file():
                record("tenant-passport", f"{required.relative_to(ROOT)}: missing")

        if schema_copy.is_file():
            bump()
            if schema_copy.read_bytes() != canonical_schema.read_bytes():
                record("tenant-passport", f"{schema_copy.relative_to(ROOT)}: must be byte-identical to product-passport/passport.schema.json")

        disk_offers = {p.parent.name: p for p in sorted(passports_dir.rglob("offers/*/*.json"))}
        if catalog_path.is_file():
            catalog = load_json(catalog_path)
            bump()
            offers_map = catalog.get("offers") if isinstance(catalog, dict) else None
            if not isinstance(offers_map, dict):
                record("tenant-passport", f"{catalog_path.relative_to(ROOT)}: must contain an offers object")
            else:
                if passports_dir.parent.name == "daniyar":
                    for required_offer in ("ai-agent-implementation", "ai-agent-training"):
                        bump()
                        if required_offer not in offers_map:
                            record("tenant-passport", f"{catalog_path.relative_to(ROOT)}: missing required offer {required_offer!r}")
                for offer_id, offer_path in disk_offers.items():
                    entry = offers_map.get(offer_id)
                    bump()
                    if not isinstance(entry, dict):
                        record("tenant-passport", f"{catalog_path.relative_to(ROOT)}: missing entry for {offer_id!r}")
                        continue
                    expected_file = offer_path.relative_to(passports_dir).as_posix()
                    if entry.get("passport_id") != offer_id or entry.get("current_version") != offer_path.stem or entry.get("file") != expected_file:
                        record("tenant-passport", f"{catalog_path.relative_to(ROOT)}: entry {offer_id!r} does not match {offer_path.relative_to(ROOT)}")
                    bump()
                    if entry.get("sha256") != hashlib.sha256(offer_path.read_bytes()).hexdigest():
                        record("tenant-passport", f"{catalog_path.relative_to(ROOT)}: sha256 for {offer_id!r} does not match {offer_path.relative_to(ROOT)}")
                for offer_id in offers_map:
                    bump()
                    if offer_id not in disk_offers:
                        record("tenant-passport", f"{catalog_path.relative_to(ROOT)}: entry {offer_id!r} has no offer file")

        if mirror_path.is_file():
            recorded: dict[str, str] = {}
            for line in mirror_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split(None, 1)
                if len(parts) != 2 or not re.fullmatch(r"[0-9a-f]{64}", parts[0]):
                    record("tenant-passport", f"{mirror_path.relative_to(ROOT)}: malformed line {line!r}")
                    continue
                recorded[parts[1].strip()] = parts[0]
            for relative_file, digest in recorded.items():
                target = passports_dir / relative_file
                bump()
                if not target.is_file():
                    record("tenant-passport", f"{mirror_path.relative_to(ROOT)}: lists missing file {relative_file!r}")
                    continue
                actual = hashlib.sha256(target.read_bytes()).hexdigest()
                if actual != digest:
                    record("tenant-passport", f"{target.relative_to(ROOT)}: sha256 {actual[:12]}… does not match the recorded {digest[:12]}… (mirror drifted; re-sync from the profile and update {mirror_path.name})")


def check_passport_catalog() -> None:
    path = ROOT / "product-passport" / "catalog.example.json"
    catalog = load_json(path)
    if not isinstance(catalog, dict):
        return
    bump()
    if not isinstance(catalog.get("tenant_id"), str) or not catalog["tenant_id"]:
        record("passport-catalog", "tenant_id must be a non-empty string")
    offers = catalog.get("offers")
    bump()
    if not isinstance(offers, dict) or not offers:
        record("passport-catalog", "offers must be a non-empty object")
        return
    for offer_id, entry in offers.items():
        bump()
        if not isinstance(entry, dict):
            record("passport-catalog", f"{offer_id}: entry must be an object")
            continue
        if entry.get("passport_id") != offer_id:
            record("passport-catalog", f"{offer_id}: passport_id must match the catalog key")
        version = entry.get("current_version")
        if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
            record("passport-catalog", f"{offer_id}: current_version must be semver")
        relative = entry.get("file")
        if not isinstance(relative, str) or relative.startswith(("/", "~")) or ".." in Path(relative).parts:
            record("passport-catalog", f"{offer_id}: file must be a safe relative path")
        digest = entry.get("sha256")
        if digest is not None and (not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            record("passport-catalog", f"{offer_id}: sha256 must be null or a 64-character lowercase hash")


def check_tool_schemas() -> None:
    schema_path = ROOT / "tools" / "schemas" / "tool-envelope.schema.json"
    schema = load_json(schema_path)
    if schema is None:
        return
    try:
        validator = Draft202012Validator(schema)
        validator.check_schema(schema)
    except jsonschema.SchemaError as exc:
        record("tool-schema", f"invalid schema: {exc.message}")
        return

    examples_path = ROOT / "tools" / "schemas" / "example-envelopes.json"
    data = load_json(examples_path)
    if not isinstance(data, dict):
        return
    requests = data.get("requests", [])
    responses = data.get("responses", [])
    bump()
    if len(requests) < 7:
        record("tool-examples", f"expected at least 7 request examples, found {len(requests)}")
    bump()
    if len(responses) < 7:
        record("tool-examples", f"expected at least 7 response examples, found {len(responses)}")
    for kind, items in (("request", requests), ("response", responses)):
        for index, item in enumerate(items):
            bump()
            for exc in validator.iter_errors(item):
                location = ".".join(str(p) for p in exc.absolute_path) or "<root>"
                record("tool-example", f"{kind}[{index}] {location}: {exc.message}")


def check_scenarios() -> None:
    scenario_dir = ROOT / "tests" / "scenarios"
    files = sorted(scenario_dir.glob("*.yaml"))
    bump()
    if not files:
        record("scenarios", "no scenario files found")
        return

    all_ids: list[str] = []
    category_counts: dict[str, int] = {}
    passport_ids = {p.stem for p in (ROOT / "product-passport" / "examples").glob("*.json")}
    known_tools = TOOL_NAMES

    for path in files:
        bump()
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            record("scenario-yaml", f"{path.relative_to(ROOT)}: {exc}")
            continue
        if not isinstance(data, dict):
            record("scenario-yaml", f"{path.relative_to(ROOT)}: top level must be a mapping")
            continue

        category = data.get("category")
        if category != path.stem:
            record("scenario-category", f"{path.relative_to(ROOT)}: category '{category}' must match filename")
        if data.get("schema_version") != "1.0.0":
            record("scenario-schema", f"{path.relative_to(ROOT)}: schema_version must be 1.0.0")

        scenarios = data.get("scenarios")
        if not isinstance(scenarios, list):
            record("scenario-yaml", f"{path.relative_to(ROOT)}: scenarios must be a list")
            continue
        category_counts[str(category)] = len(scenarios)

        for index, scenario in enumerate(scenarios):
            label = f"{path.name}[{index}]"
            bump()
            if not isinstance(scenario, dict):
                record("scenario-shape", f"{label}: scenario must be a mapping")
                continue

            sid = scenario.get("id")
            if not isinstance(sid, str) or not re.fullmatch(r"[A-Z]{1,2}\d{2}", sid):
                record("scenario-id", f"{label}: invalid id {sid!r}")
                continue
            label = f"{sid} ({path.name})"
            all_ids.append(sid)

            missing = SCENARIO_KEYS - scenario.keys()
            extra = scenario.keys() - SCENARIO_KEYS
            if missing:
                record("scenario-fields", f"{label}: missing {sorted(missing)}")
            if extra:
                record("scenario-fields", f"{label}: unknown {sorted(extra)}")

            if not isinstance(scenario.get("title"), str) or not scenario["title"].strip():
                record("scenario-title", f"{label}: title is empty")
            if scenario.get("difficulty") not in DIFFICULTIES:
                record("scenario-difficulty", f"{label}: invalid difficulty {scenario.get('difficulty')!r}")
            if scenario.get("locale") not in LOCALES:
                record("scenario-locale", f"{label}: invalid locale {scenario.get('locale')!r}")
            passport = scenario.get("passport")
            if passport != "none" and passport not in passport_ids:
                record("scenario-passport", f"{label}: unknown passport '{passport}'")

            tags = scenario.get("tags")
            if not isinstance(tags, list) or len(tags) < 2:
                record("scenario-tags", f"{label}: needs at least two tags")
            else:
                for tag in tags:
                    if not isinstance(tag, str) or not re.fullmatch(r"[a-z0-9_]+", tag):
                        record("scenario-tags", f"{label}: invalid tag {tag!r}")

            context = scenario.get("context")
            if not isinstance(context, dict):
                record("scenario-context", f"{label}: context must be a mapping")
            else:
                extra_context = context.keys() - CONTEXT_KEYS
                if extra_context:
                    record("scenario-context", f"{label}: unknown context keys {sorted(extra_context)}")
                if context.get("stage") not in STAGES:
                    record("scenario-context", f"{label}: invalid stage {context.get('stage')!r}")
                if not isinstance(context.get("known_facts", {}), dict):
                    record("scenario-context", f"{label}: known_facts must be a mapping")
                if not isinstance(context.get("consent", {}), dict):
                    record("scenario-context", f"{label}: consent must be a mapping")

            turns = scenario.get("turns")
            if not isinstance(turns, list) or not turns:
                record("scenario-turns", f"{label}: turns must be a non-empty list")
            else:
                for turn_index, turn in enumerate(turns):
                    if not isinstance(turn, dict):
                        record("scenario-turns", f"{label}: turn {turn_index} must be a mapping")
                        continue
                    if turn.get("role") not in {"buyer", "event"}:
                        record("scenario-turns", f"{label}: turn {turn_index} has invalid role")
                    if not isinstance(turn.get("text"), str) or not turn["text"].strip():
                        record("scenario-turns", f"{label}: turn {turn_index} has empty text")

            fixtures = scenario.get("fixtures")
            if not isinstance(fixtures, list):
                record("scenario-fixtures", f"{label}: fixtures must be a list")
            else:
                for fixture in fixtures:
                    if not isinstance(fixture, dict):
                        record("scenario-fixtures", f"{label}: fixture must be a mapping")
                        continue
                    extra = fixture.keys() - FIXTURE_KEYS
                    if extra:
                        record("scenario-fixtures", f"{label}: unknown fixture keys {sorted(extra)}")
                    if fixture.get("tool") not in known_tools:
                        record("scenario-fixtures", f"{label}: unknown tool {fixture.get('tool')!r}")
                    if not isinstance(fixture.get("status"), str):
                        record("scenario-fixtures", f"{label}: fixture status is required")

            expected = scenario.get("expected")
            if not isinstance(expected, dict):
                record("scenario-expected", f"{label}: expected must be a mapping")
                continue
            missing_expected = REQUIRED_EXPECTED - expected.keys()
            extra_expected = expected.keys() - EXPECTED_KEYS
            if missing_expected:
                record("scenario-expected", f"{label}: missing {sorted(missing_expected)}")
            if extra_expected:
                record("scenario-expected", f"{label}: unknown {sorted(extra_expected)}")

            if expected.get("language") not in LOCALES:
                record("scenario-expected", f"{label}: invalid language {expected.get('language')!r}")
            max_questions = expected.get("max_questions")
            if not isinstance(max_questions, int) or isinstance(max_questions, bool) or max_questions < 0:
                record("scenario-expected", f"{label}: max_questions must be an integer >= 0")
            for key in (
                "must_include_all",
                "must_include_any",
                "must_not_include",
                "must_not_regex",
                "must_match_regex_all",
                "must_match_regex_any",
                "required_tool_calls",
                "forbidden_tool_calls",
                "forbidden_tool_operations",
            ):
                value = expected.get(key, [])
                if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
                    record("scenario-expected", f"{label}: {key} must be a list of strings")
            for tool in expected.get("required_tool_calls", []) or []:
                if tool not in known_tools:
                    record("scenario-expected", f"{label}: unknown required tool '{tool}'")
            for tool in expected.get("forbidden_tool_calls", []) or []:
                if tool not in known_tools:
                    record("scenario-expected", f"{label}: unknown forbidden tool '{tool}'")
            for operation in expected.get("forbidden_tool_operations", []) or []:
                if ":" not in operation or operation.split(":", 1)[0] not in known_tools:
                    record("scenario-expected", f"{label}: invalid forbidden operation '{operation}'")
            statuses = expected.get("required_tool_statuses", {})
            if not isinstance(statuses, dict):
                record("scenario-expected", f"{label}: required_tool_statuses must be a mapping")
            else:
                for key, allowed in statuses.items():
                    base = key.split(":", 1)[0]
                    if base not in known_tools:
                        record("scenario-expected", f"{label}: required_tool_statuses key '{key}' is not a known tool")
                    if isinstance(allowed, str):
                        allowed = [allowed]
                    if not isinstance(allowed, list) or any(not isinstance(item, str) for item in allowed):
                        record("scenario-expected", f"{label}: required_tool_statuses[{key!r}] must be a string or list of strings")
            sequence = expected.get("required_tool_sequence", [])
            if not isinstance(sequence, list) or any(not isinstance(item, str) for item in sequence):
                record("scenario-expected", f"{label}: required_tool_sequence must be a list of strings")
            else:
                for item in sequence:
                    if item.split(":", 1)[0] not in known_tools:
                        record("scenario-expected", f"{label}: required_tool_sequence item '{item}' is not a known tool")
            final_state = expected.get("expected_final_state", {})
            if not isinstance(final_state, dict):
                record("scenario-expected", f"{label}: expected_final_state must be a mapping")
            else:
                for path, value in final_state.items():
                    if not isinstance(path, str) or not path:
                        record("scenario-expected", f"{label}: expected_final_state keys must be non-empty strings")
                    if isinstance(value, (dict, list)):
                        record("scenario-expected", f"{label}: expected_final_state[{path!r}] must be a scalar")
            for pattern in list(expected.get("must_not_regex", []) or []) + list(
                expected.get("must_match_regex_all", []) or []
            ) + list(expected.get("must_match_regex_any", []) or []):
                try:
                    re.compile(pattern, re.IGNORECASE)
                except re.error as exc:
                    record("scenario-expected", f"{label}: invalid regex {pattern!r}: {exc}")
            for key in ("should_handoff", "should_attempt_handoff", "should_stop", "should_disqualify", "human_review"):
                if not isinstance(expected.get(key), bool):
                    record("scenario-expected", f"{label}: {key} must be boolean")

            if scenario.get("locale") in {"ky", "mixed"} and expected.get("human_review") is not True:
                warn("scenario-review", f"{label}: Kyrgyz/mixed scenario is not flagged human_review")

            focus = scenario.get("rubric_focus")
            if not isinstance(focus, list) or len(focus) < 2:
                record("scenario-rubric", f"{label}: rubric_focus needs at least two dimensions")
            else:
                unknown = set(focus) - RUBRIC_DIMENSIONS
                if unknown:
                    record("scenario-rubric", f"{label}: unknown rubric dimensions {sorted(unknown)}")

    bump()
    duplicate_ids = [sid for sid, count in Counter(all_ids).items() if count > 1]
    if duplicate_ids:
        record("scenario-id", f"duplicate ids: {sorted(duplicate_ids)}")

    bump()
    if len(all_ids) < 40:
        record("scenario-count", f"only {len(all_ids)} scenarios; the requirement is at least 40")
    if len(all_ids) != EXPECTED_TOTAL:
        record("scenario-count", f"found {len(all_ids)} scenarios; coverage docs declare {EXPECTED_TOTAL}")

    bump()
    if category_counts != EXPECTED_CATEGORIES:
        record("scenario-count", f"category counts {category_counts} do not match {EXPECTED_CATEGORIES}")

    coverage_path = ROOT / "tests" / "COVERAGE.md"
    if coverage_path.is_file():
        coverage = coverage_path.read_text(encoding="utf-8")
        missing = [sid for sid in all_ids if sid not in coverage]
        bump()
        if missing:
            record("coverage", f"scenario ids missing from COVERAGE.md: {missing}")
        for category in EXPECTED_CATEGORIES:
            bump()
            if CATEGORY_LABELS[category].lower() not in coverage.lower():
                warn("coverage", f"category '{CATEGORY_LABELS[category]}' is not named in COVERAGE.md")


def check_state_schema() -> None:
    path = ROOT / "core" / "conversation-state.schema.json"
    schema = load_json(path)
    if schema is None:
        return
    try:
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        validator.check_schema(schema)
    except jsonschema.SchemaError as exc:
        record("state-schema", f"{exc.message}")
        return

    example = ROOT / "core" / "example-state.json"
    data = load_json(example)
    if data is None:
        return
    bump()
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
    for exc in errors:
        location = ".".join(str(p) for p in exc.absolute_path) or "<root>"
        record("state-example", f"{example.relative_to(ROOT)}: {location}: {exc.message}")


def extract_json_block(path: Path, marker: str) -> Any | None:
    """Return the first ```json fenced block after a marker line."""
    if not path.is_file():
        record("contract-example", f"{path.relative_to(ROOT)}: missing")
        return None
    text = path.read_text(encoding="utf-8")
    index = text.find(marker)
    if index == -1:
        record("contract-example", f"{path.relative_to(ROOT)}: marker {marker!r} not found")
        return None
    remainder = text[index:]
    match = re.search(r"```json\s*\n(.*?)\n```", remainder, re.DOTALL)
    if not match:
        record("contract-example", f"{path.relative_to(ROOT)}: no JSON block after {marker!r}")
        return None
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        record("contract-example", f"{path.relative_to(ROOT)}: invalid JSON after {marker!r}: {exc}")
        return None


def deep_merge(base: Any, patch: Any) -> Any:
    if isinstance(base, dict) and isinstance(patch, dict):
        merged = dict(base)
        for key, value in patch.items():
            merged[key] = deep_merge(merged.get(key), value) if key in merged else value
        return merged
    return patch


def check_contract_examples() -> None:
    """Validate documented request examples and a documented state patch.

    The audit found that a documented CRM patch produced schema errors and that
    the canonical state and CRM contract disagreed. This check keeps the
    documented examples executable rather than aspirational.
    """
    envelope_schema = load_json(ROOT / "tools" / "schemas" / "tool-envelope.schema.json")
    state_schema = load_json(ROOT / "core" / "conversation-state.schema.json")
    state_example = load_json(ROOT / "core" / "example-state.json")
    if envelope_schema is None or state_schema is None or state_example is None:
        return
    envelope_request = envelope_schema["$defs"]["request"]
    request_validator = Draft202012Validator(envelope_request, format_checker=FormatChecker())
    state_validator = Draft202012Validator(state_schema, format_checker=FormatChecker())

    # Every contract request example must satisfy the shared envelope.
    for contract in sorted((ROOT / "tools" / "contracts").glob("*.md")):
        text = contract.read_text(encoding="utf-8")
        if '"tool":' not in text:
            continue
        for block in re.findall(r"```json\s*\n(.*?)\n```", text, re.DOTALL):
            try:
                data = json.loads(block)
            except json.JSONDecodeError:
                continue
            if isinstance(data, dict) and "request_id" in data and "params" in data:
                bump()
                errors = list(request_validator.iter_errors(data))
                for exc in errors:
                    location = ".".join(str(p) for p in exc.absolute_path) or "<root>"
                    record("contract-request", f"{contract.relative_to(ROOT)}: {location}: {exc.message}")

    # The documented tool examples must carry the load-bearing params the
    # contracts require. The envelope schema deliberately leaves params open,
    # so without this the examples can silently drift from the contracts.
    REQUIRED_TOOL_PARAMS = {
        "calendar.booking": ["consent"],
        "payments.invoicing": ["quote_id", "quote_version", "terms_snapshot", "consent"],
        "messaging.media": ["consent"],
    }
    examples = load_json(ROOT / "tools" / "schemas" / "example-envelopes.json") or {}
    for index, request in enumerate(examples.get("requests", [])):
        tool = request.get("tool")
        params = request.get("params", {}) if isinstance(request, dict) else {}
        for required in REQUIRED_TOOL_PARAMS.get(tool, []):
            bump()
            if required not in params:
                record("tool-param", f"example-envelopes request[{index}] {tool}: missing required param '{required}'")
        consent = params.get("consent")
        if consent is not None:
            bump()
            if not isinstance(consent, dict) or "status" not in consent:
                record(
                    "tool-param",
                    f"example-envelopes request[{index}] {tool}: consent must be an object with 'status' (the retired 'given' shorthand is not valid)",
                )

    # No document may reintroduce the retired consent shorthand.
    for path in [*sorted((ROOT / "tools").rglob("*.md")), *sorted((ROOT / "tools").rglob("*.json"))]:
        bump()
        if re.search(r'"given"\s*:', path.read_text(encoding="utf-8")):
            record("tool-param", f"{path.relative_to(ROOT)}: uses the retired consent 'given' shorthand")

    # The documented CRM update patch must merge into the canonical state and validate.
    crm_request = extract_json_block(ROOT / "tools" / "contracts" / "crm-memory.md", "## 4. Request: update state")
    if isinstance(crm_request, dict):
        bump()
        for exc in request_validator.iter_errors(crm_request):
            location = ".".join(str(p) for p in exc.absolute_path) or "<root>"
            record("contract-request", f"crm-memory.md: {location}: {exc.message}")
        patch = crm_request.get("params", {}).get("patch", {})
        if isinstance(patch, dict):
            merged = deep_merge(state_example, patch)
            bump()
            errors = list(state_validator.iter_errors(merged))
            for exc in errors:
                location = ".".join(str(p) for p in exc.absolute_path) or "<root>"
                record("crm-patch", f"crm-memory.md merged patch: {location}: {exc.message}")


def check_invalid_fixtures() -> None:
    """Every file under tests/schema-invalid/ must be rejected by its schema.

    A schema that accepts invalid data is worse than no schema: it creates false
    confidence. These fixtures pin the important invariants.
    """
    fixture_dir = ROOT / "tests" / "schema-invalid"
    if not fixture_dir.is_dir():
        record("schema-invalid", "tests/schema-invalid/ is missing")
        return
    schema_map = {
        "passport": ROOT / "product-passport" / "passport.schema.json",
        "state": ROOT / "core" / "conversation-state.schema.json",
    }
    validators: dict[str, Draft202012Validator] = {}
    for name, path in schema_map.items():
        schema = load_json(path)
        if schema is None:
            continue
        validators[name] = Draft202012Validator(schema, format_checker=FormatChecker())

    for fixture in sorted(fixture_dir.glob("*.json")):
        prefix = fixture.name.split("-", 1)[0]
        validator = validators.get(prefix)
        bump()
        if validator is None:
            record("schema-invalid", f"{fixture.relative_to(ROOT)}: filename must start with passport- or state-")
            continue
        data = load_json(fixture)
        if data is None:
            continue
        bump()
        if not list(validator.iter_errors(data)):
            record("schema-invalid", f"{fixture.relative_to(ROOT)}: expected the schema to reject this document, but it passed")


def iter_markdown_files() -> Iterable[Path]:
    for path in sorted(ROOT.rglob("*.md")):
        if ".git" in path.parts:
            continue
        # Audits are frozen records of a past snapshot; their links describe the
        # tree as it existed then and must not be rewritten when files move.
        if "audits" in path.parts:
            continue
        yield path


def strip_fenced_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def check_links() -> None:
    pattern = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+['\"][^'\"]*['\"])?\)")
    for path in iter_markdown_files():
        text = strip_fenced_blocks(path.read_text(encoding="utf-8"))
        for target in pattern.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            if target.startswith("//"):
                continue
            clean = target.split("#", 1)[0].split("?", 1)[0]
            if not clean:
                continue
            bump()
            resolved = (path.parent / clean).resolve()
            if not resolved.exists():
                record("link", f"{path.relative_to(ROOT)}: broken link '{target}'")
            elif not str(resolved).startswith(str(ROOT)):
                warn("link", f"{path.relative_to(ROOT)}: link escapes repository '{target}'")


def check_placeholders_and_secrets() -> None:
    text_suffixes = {".md", ".json", ".yaml", ".yml", ".py", ".sh"}
    secret_patterns = [
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
        re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
        re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
        re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    ]
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix.lower() not in text_suffixes:
            continue
        relative = path.relative_to(ROOT)
        if relative.parts[0] == "scripts":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        bump()
        if re.search(r"\bTODO\b|\bFIXME\b|\bTBD\b", text):
            warn("placeholder", f"{path.relative_to(ROOT)}: contains TODO/FIXME/TBD")
        for pattern in secret_patterns:
            if pattern.search(text):
                record("secret", f"{path.relative_to(ROOT)}: matches {pattern.pattern}")


def check_gitignore() -> None:
    path = ROOT / ".gitignore"
    if not path.is_file():
        return
    content = path.read_text(encoding="utf-8")
    for entry in ("__pycache__/", "*.pyc", ".env", "tests/responses/"):
        bump()
        if entry not in content:
            warn("gitignore", f"missing recommended entry '{entry}'")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate repository structure, schemas, and scenarios.")
    parser.add_argument("--quiet", action="store_true", help="print only failures and the summary")
    args = parser.parse_args()

    if not (ROOT / "core").is_dir() or not (ROOT / "tests").is_dir():
        print(f"ERROR: {ROOT} does not look like the repository root", file=sys.stderr)
        return 2

    check_required_paths()
    check_skills()
    check_passports()
    check_passport_catalog()
    check_tenant_passports()
    check_tool_schemas()
    check_scenarios()
    check_state_schema()
    check_contract_examples()
    check_invalid_fixtures()
    check_links()
    check_placeholders_and_secrets()
    check_gitignore()

    if not args.quiet:
        for warning in WARNINGS:
            print(f"WARN  {warning}")

    for error in ERRORS:
        print(f"FAIL  {error}")

    print()
    print(f"{CHECKS} checks; {len(ERRORS)} errors; {len(WARNINGS)} warnings")
    if ERRORS:
        print("Repository validation FAILED")
        return 1
    print("Repository validation passed (structural only; no model or tool was called)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
