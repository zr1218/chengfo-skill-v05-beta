#!/usr/bin/env python3
"""Offline tests for the planned v0.5 deepening builders.

Scope: witness hashes / evidence anchors, the four new limited internal draft
modules, their evidence join, and the fail-closed project truth table.

The tests are conservative:
  * they never write into the repository's generated ``data/`` directory;
  * ``v05_course`` / ``v05`` tests skip cleanly while those modules are absent;
  * generated-artifact tests skip cleanly while the generated files are absent;
  * in-memory builder calls and tampered-witness checks use temporary fixtures.
"""
from __future__ import annotations

import importlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
for _path in (str(ROOT), str(SCRIPTS)):
    if _path not in sys.path:
        sys.path.insert(0, _path)

DATA = ROOT / "data"
WITNESS_DIR_REL = Path("data") / "source_witnesses"

# The four modules the deepening batch is allowed to add.
NEW_MODULE_IDS = {"T1-L2", "T1-L3", "T2-L2", "T2-L3"}
NEW_MODULE_ORDER = ["T1-L2", "T1-L3", "T2-L2", "T2-L3"]
# Modules that must stay blocked because no adequate source exists yet.
STILL_BLOCKED_MODULE_IDS = {"T3-L2", "T3-L3", "T4-L3"}

EXPECTED_GENERATED_FILES = (
    "witness-verification.json",
    "source-discovery.json",
    "v05-course-pack.json",
    "v05-project-truth-table.json",
)

# Only these sources may back course evidence.  In particular T1925 is a
# scope-control witness and is NOT a course source.
ALLOWED_EVIDENCE_SOURCE_IDS = {
    "V05-PALI-MN22",
    "V05-PALI-SN12.15",
    "V05-PALI-SN56.11",
    "V05-CBETA-X0549",
    "V05-CBETA-T1712",
    "V05-TIPITAKA-DHP-ATT",
}

EXPECTED_TRUTH_COUNTS = {
    "limited_internal_draft_modules": 9,
    "blocked_source_modules": 3,
    "modules_accepted_complete": 0,
    "draft_course_units": 10,
    "author_listed_course_objectives": 37,
    "real_expert_signatures": 0,
    "rights_cleared_sources": 0,
    "real_model_runs": 0,
    "real_human_semantic_ratings": 0,
    "real_user_trial_activities": 0,
}


def _load_module(name):
    """Import a planned module, skipping only when it does not exist yet."""
    try:
        spec = importlib.util.find_spec(name)
    except (ImportError, ValueError):
        spec = None
    if spec is None:
        raise unittest.SkipTest(f"planned module not present yet: {name}")
    return importlib.import_module(name)


def _load_generated(name):
    """Load a generated data document, skipping only when it is absent."""
    path = DATA / name
    if not path.is_file():
        raise unittest.SkipTest(f"generated data not present yet: data/{name}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise AssertionError(f"generated data is not valid JSON: data/{name}: {exc}")


def _walk_pairs(value, path="$"):
    """Yield (json_path, key, value) for every mapping entry below value."""
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}"
            yield child_path, key, child
            yield from _walk_pairs(child, child_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _walk_pairs(child, f"{path}[{index}]")


def _collect_referenced_ids(value, keys):
    """Collect string ids stored under any of ``keys`` anywhere in the tree.

    Returns (ids, malformed_locations).  ``evidence_ids`` values must be lists
    of strings; a bare string under ``evidence_id`` is also accepted.
    """
    found, malformed = [], []

    def visit(node, path):
        if isinstance(node, dict):
            for key, child in node.items():
                child_path = f"{path}.{key}"
                if key in keys:
                    if isinstance(child, str):
                        found.append(child)
                    elif isinstance(child, list):
                        for index, item in enumerate(child):
                            if isinstance(item, str):
                                found.append(item)
                            else:
                                malformed.append(f"{child_path}[{index}]")
                    else:
                        malformed.append(child_path)
                else:
                    visit(child, child_path)
        elif isinstance(node, list):
            for index, child in enumerate(node):
                visit(child, f"{path}[{index}]")

    visit(value, "$")
    return found, malformed


class _VerificationContract:
    """Shared assertions for the witness-verification document."""

    def check_verification(self, doc, label="verification"):
        self.assertIsInstance(doc, dict, f"{label}: not an object")
        counts = doc.get("counts")
        self.assertIsInstance(counts, dict, f"{label}: missing counts")
        self.assertEqual(counts.get("witnesses_expected"), 11, label)
        self.assertEqual(counts.get("hashes_ok"), 11, label)
        self.assertEqual(counts.get("evidence_anchors"), 28, label)
        self.assertEqual(counts.get("anchors_ok"), 28, label)
        self.assertEqual(list(doc.get("errors") or []), [], f"{label}: errors reported")

        witnesses = doc.get("witnesses")
        self.assertIsInstance(witnesses, list, f"{label}: witnesses not a list")
        self.assertEqual(len(witnesses), 11, f"{label}: witness rows")
        rels = [w.get("witness_rel") for w in witnesses]
        self.assertEqual(len(set(rels)), 11, f"{label}: witness rows not unique")
        for row in witnesses:
            rel = row.get("witness_rel")
            self.assertIs(row.get("hash_ok"), True, f"{label}: hash not ok: {rel}")
            self.assertIs(row.get("exists"), True, f"{label}: witness missing: {rel}")
            self.assertEqual(row.get("sha256"), row.get("expected_sha256"), rel)
            self.assertEqual(len(str(row.get("sha256", ""))), 64, rel)

        evidence = doc.get("evidence")
        self.assertIsInstance(evidence, list, f"{label}: evidence not a list")
        self.assertEqual(len(evidence), 28, f"{label}: evidence anchor rows")
        ids = [e.get("evidence_id") for e in evidence]
        self.assertEqual(len(set(ids)), 28, f"{label}: evidence ids not unique")
        for entry in evidence:
            eid = entry.get("evidence_id")
            self.assertIs(entry.get("verified"), True, f"{label}: unverified anchor {eid}")
            self.assertTrue(str(eid).startswith("EV-"), f"{label}: bad evidence id {eid!r}")
            source_id = entry.get("source_id")
            self.assertIn(source_id, ALLOWED_EVIDENCE_SOURCE_IDS,
                          f"{label}: unexpected evidence source {source_id!r} for {eid}")
            self.assertNotIn("1925", str(source_id).lower(), f"{label}: T1925 evidence {eid}")
            self.assertNotIn("1925", str(entry.get("locator", "")).lower(),
                             f"{label}: T1925 locator in {eid}")


class _SourceDiscoveryContract:
    """Shared assertions for the source-discovery document."""

    def check_source_discovery(self, doc, label="source-discovery"):
        self.assertIsInstance(doc, dict, f"{label}: not an object")
        counts = doc.get("counts")
        self.assertIsInstance(counts, dict, f"{label}: missing counts")
        self.assertEqual(counts.get("project_rights_cleared"), 0, label)
        self.assertEqual(counts.get("real_expert_reviews"), 0, label)
        self.assertEqual(counts.get("new_sources_with_verified_locators_pending_rights"), 6, label)
        self.assertNotIn("new_course_usable_sources", counts,
                         f"{label}: un-cleared sources must not be called usable")
        for key, value in counts.items():
            if "cleared" in key.lower():
                self.assertFalse(value, f"{label}: counts[{key}] must stay fail-closed")

        sources = doc.get("new_sources")
        self.assertIsInstance(sources, list, f"{label}: new_sources not a list")
        self.assertEqual(len(sources), 6, f"{label}: new sources")
        ids = [s.get("source_id") for s in sources]
        self.assertEqual(len(set(ids)), 6, f"{label}: duplicate source ids")
        for source in sources:
            sid = source.get("source_id")
            self.assertIs(source.get("project_cleared"), False,
                          f"{label}: source claims project clearance: {sid}")
            for key in ("source_id", "witness_rel", "url", "title"):
                self.assertNotIn("1925", str(source.get(key, "")).lower(),
                                 f"{label}: T1925 offered as a course source in {key}: {sid}")

        blocked = doc.get("still_blocked")
        if isinstance(blocked, dict):
            blocked_ids = set(blocked)
        elif isinstance(blocked, list):
            blocked_ids = {str(item) for item in blocked}
        else:
            blocked_ids = set()
        self.assertEqual(blocked_ids, STILL_BLOCKED_MODULE_IDS,
                         f"{label}: still_blocked must name exactly the three blocked modules")

        status = str(doc.get("status", ""))
        self.assertNotIn("accepted_complete", status, f"{label}: status claims acceptance")
        self.assertNotIn("rights_cleared_true", status, f"{label}: status claims clearance")


class _CoursePackContract:
    """Shared assertions for the v0.5 course pack."""

    def check_course_pack(self, pack, verification, label="course pack"):
        self.assertIsInstance(pack, dict, f"{label}: not an object")
        schema = pack.get("schema_version")
        self.assertIsInstance(schema, str, f"{label}: schema_version missing")
        self.assertTrue(schema.endswith("-course-pack"),
                        f"{label}: schema_version must end with -course-pack, got {schema!r}")
        self.assertEqual(pack.get("status"), "limited_internal_drafts_not_accepted", label)

        modules = pack.get("modules")
        self.assertIsInstance(modules, list, f"{label}: modules not a list")
        self.assertEqual(len(modules), 4, f"{label}: only the four new modules are in the pack")
        module_ids = [m.get("module_id") for m in modules]
        self.assertEqual(len(set(module_ids)), 4, f"{label}: duplicate module ids")
        self.assertEqual(set(module_ids), NEW_MODULE_IDS, label)
        self.assertEqual(set(pack.get("new_module_ids") or []), NEW_MODULE_IDS,
                         f"{label}: top-level new_module_ids must be exactly the four new modules")
        self.assertFalse(STILL_BLOCKED_MODULE_IDS & set(module_ids),
                         f"{label}: blocked modules must not appear in the course pack")

        # Evidence references: build the verified universe from the supplied
        # verification document; every id used anywhere in the pack must be in
        # it, verified True, and come from an allowed (non-T1925) source.
        evidence = verification.get("evidence")
        self.assertIsInstance(evidence, list, f"{label}: missing verification evidence")
        verified = {e.get("evidence_id"): e for e in evidence if e.get("verified") is True}
        self.assertEqual(len(verified), 28, f"{label}: verified evidence universe")

        used_raw, malformed = _collect_referenced_ids(pack, {"evidence_ids", "evidence_id"})
        self.assertEqual(malformed, [], f"{label}: malformed evidence id references: {malformed}")
        used = set(used_raw)
        self.assertGreater(len(used), 0, f"{label}: course uses no evidence ids at all")
        for eid in sorted(used):
            self.assertIn(eid, verified, f"{label}: evidence id not verified: {eid}")
            entry = verified[eid]
            self.assertIs(entry.get("verified"), True, f"{label}: evidence not verified: {eid}")
            self.assertNotIn("1925", eid.lower(), f"{label}: T1925 evidence id used: {eid}")
            self.assertIn(entry.get("source_id"), ALLOWED_EVIDENCE_SOURCE_IDS,
                          f"{label}: evidence {eid} comes from a disallowed source "
                          f"{entry.get('source_id')!r}")
            self.assertNotIn("1925", str(entry.get("source_id", "")).lower(),
                             f"{label}: T1925-backed evidence used: {eid}")
            self.assertNotIn("1925", str(entry.get("locator", "")).lower(),
                             f"{label}: T1925 locator used: {eid}")

        # Explicit source references in the pack must not point at T1925 or at
        # any source outside the verified universe for this batch.
        source_refs, bad_source_refs = _collect_referenced_ids(
            pack, {"source_ids", "source_id"})
        self.assertEqual(bad_source_refs, [], f"{label}: malformed source references")
        for sid in source_refs:
            self.assertNotIn("1925", sid.lower(), f"{label}: T1925 source id used: {sid}")
            self.assertIn(sid, ALLOWED_EVIDENCE_SOURCE_IDS,
                          f"{label}: unexpected source id used: {sid}")

        # Rights and review must stay fail-closed wherever they are recorded.
        for json_path, key, value in _walk_pairs(pack):
            lowered = key.lower()
            if "cleared" in lowered:
                self.assertFalse(value, f"{label}: {json_path} claims clearance: {value!r}")
            if lowered in {
                "v05_complete", "release_authorized", "final_acceptance",
                "accepted", "modules_accepted_complete", "all_scoped_goals_have_sufficient_evidence",
            }:
                self.assertFalse(value, f"{label}: {json_path} claims acceptance: {value!r}")

        for module in modules:
            mid = module.get("module_id")
            where = f"{label}[{mid}]"
            for key in ("course_id", "title"):
                self.assertIsInstance(module.get(key), str, f"{where}: missing {key}")
                self.assertTrue(module.get(key).strip(), f"{where}: empty {key}")
            self.assertEqual(module.get("status"), "limited_internal_draft_unreviewed", where)
            self.assertTrue(str(module.get("review_status", "")).startswith("pending"),
                            f"{where}: review_status must be pending, got "
                            f"{module.get('review_status')!r}")
            self.assertIs(module.get("project_rights_cleared"), False, where)
            self.assertIs(module.get("expert_review_received"), False, where)
            self.assertIs(module.get("real_learning_evaluation"), False, where)

            lessons = module.get("lessons")
            self.assertIsInstance(lessons, list, f"{where}: lessons not a list")
            self.assertEqual(len(lessons), 1, f"{where}: exactly one lesson expected")

            objective_total = 0
            for lesson in lessons:
                objectives = lesson.get("objectives")
                self.assertIsInstance(objectives, list, f"{where}: lesson objectives not a list")
                objective_total += len(objectives)
                self.assertGreater(len(objectives), 0, f"{where}: lesson has no objectives")

                sections = lesson.get("content_sections")
                self.assertIsInstance(sections, list, f"{where}: content_sections not a list")
                self.assertGreater(len(sections), 0, f"{where}: lesson has no content sections")
                for index, section in enumerate(sections):
                    self.assertIsInstance(section, dict, f"{where}: section {index} not an object")
                    section_ids = section.get("evidence_ids")
                    self.assertIsInstance(section_ids, list,
                                          f"{where}: content_sections[{index}] missing evidence_ids")
                    self.assertGreater(len(section_ids),
                                       0, f"{where}: content_sections[{index}] has no evidence_ids")
                    for eid in section_ids:
                        self.assertIsInstance(eid, str,
                                              f"{where}: section {index} evidence id not a string")
                text_present = any(
                    isinstance(s.get("text"), str) and s.get("text").strip()
                    for s in sections
                )
                self.assertTrue(text_present, f"{where}: content sections carry no text")

                assessment = lesson.get("assessment")
                self.assertIsInstance(assessment, dict, f"{where}: assessment not an object")
                items = assessment.get("items")
                self.assertIsInstance(items, list, f"{where}: assessment.items not a list")
                self.assertGreaterEqual(len(items), 4,
                                        f"{where}: assessment needs at least 4 items")
                for item in items:
                    self.assertIsInstance(item, dict, f"{where}: assessment item not an object")
                    self.assertIsInstance(item.get("item_id"), str,
                                          f"{where}: assessment item missing item_id")
                    self.assertTrue(item.get("item_id").strip(),
                                    f"{where}: empty assessment item_id")
            self.assertEqual(objective_total, 3, f"{where}: expected 3 objectives in total")


class WitnessVerificationTests(unittest.TestCase, _VerificationContract, _SourceDiscoveryContract):
    """These tests run as soon as v05_sources.py exists (no generated data needed)."""

    def test_verify_witnesses_counts_hashes_and_anchors(self):
        v05_sources = _load_module("v05_sources")
        result = v05_sources.verify_witnesses(ROOT)
        self.check_verification(result, label="verify_witnesses(ROOT)")
        self.assertEqual(result["counts"]["hashes_ok"], 11)
        self.assertEqual(result["counts"]["evidence_anchors"], 28)
        self.assertEqual(result["counts"]["anchors_ok"], 28)

    def test_cbeta_attribution_anchors_quote_the_roles_they_name(self):
        """Regression: 0852b12 mentions Tiantai, but it is not the title/author."""
        v05_sources = _load_module("v05_sources")
        evidence = {e["evidence_id"]: e for e in v05_sources.verify_witnesses(ROOT)["evidence"]}
        expected = {
            "EV-x0549:title": ("0852b03", "般若波羅蜜多心經正眼"),
            "EV-x0549:translator": ("0852b05", "唐三藏法師玄奘譯"),
            "EV-x0549:author": ("0852b06", "明武林後學大文述"),
            "EV-x0549:five_chapters": ("0852b12", "天台大師"),
        }
        for eid, (line, wording) in expected.items():
            entry = evidence[eid]
            self.assertIn(line, entry["locator"], eid)
            self.assertIn(wording, entry["original_text"], eid)
            self.assertTrue(entry["verified"], eid)

    def test_commentary_evidence_stores_bounded_excerpt_not_whole_node(self):
        v05_sources = _load_module("v05_sources")
        evidence = {e["evidence_id"]: e for e in v05_sources.verify_witnesses(ROOT)["evidence"]}
        long_node = evidence["EV-tipitaka:para12"]
        self.assertLess(len(long_node["original_text"]), 200,
                        "stored evidence must be the bounded cited phrase, not the 1,628-char node")
        self.assertGreater(long_node["ssr_para_pali_node_chars"], 1000,
                           "the full node length/hash may be retained as provenance")
        self.assertEqual(long_node["selector"], "all .ssr-para-pali nodes in document order")
        self.assertEqual(long_node["ssr_para_pali_node_ordinal_1_based"], 12)
        self.assertIn("heading", long_node["ordinal_scope"])
        self.assertIn("not a prose paragraph number", long_node["ordinal_scope"])
        self.assertTrue(any("未清权" in e["use_limit"] for e in evidence.values()
                            if e["source_id"] == "V05-TIPITAKA-DHP-ATT"))

    def test_new_pali_rights_notes_do_not_invent_prior_clearance(self):
        v05_sources = _load_module("v05_sources")
        docs = v05_sources.build_sources(ROOT)
        for source in docs["source-discovery.json"]["new_sources"]:
            note = source["rights_observed"]
            self.assertNotIn("prior M4-10", note)
            self.assertNotIn("treated as public-domain", note)
            self.assertIs(source["project_cleared"], False)
            if source["source_id"] in {"V05-CBETA-X0549", "V05-CBETA-T1712"}:
                self.assertIn("non-commercial", note)
                self.assertIn("未确认", note)
        sn = next(s for s in docs["source-discovery.json"]["new_sources"]
                  if s["source_id"] == "V05-PALI-SN56.11")
        self.assertIn("project_clearance_pending", sn["rights_observed"])
        self.assertIn("无权利依据", sn["rights_observed"])

    def test_verify_witnesses_detects_changed_witness_bytes(self):
        v05_sources = _load_module("v05_sources")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / WITNESS_DIR_REL, root / WITNESS_DIR_REL)
            target = root / WITNESS_DIR_REL / "bilara" / "mn22-root.json"
            # A trailing newline keeps the JSON valid but changes the bytes.
            target.write_bytes(target.read_bytes() + b"\n")
            result = v05_sources.verify_witnesses(root)
            self.assertEqual(result["counts"]["hashes_ok"], 10)
            self.assertEqual(result["counts"]["evidence_anchors"], 28)
            self.assertEqual(result["counts"]["anchors_ok"], 28)
            self.assertTrue(any("hash mismatch" in str(err) for err in result["errors"]))
            tampered = next(row for row in result["witnesses"]
                            if row["witness_rel"] == "bilara/mn22-root.json")
            self.assertIs(tampered["hash_ok"], False)
            self.assertIs(tampered["exists"], True)

    def test_verify_witnesses_detects_changed_anchor_text(self):
        v05_sources = _load_module("v05_sources")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / WITNESS_DIR_REL, root / WITNESS_DIR_REL)
            target = root / WITNESS_DIR_REL / "bilara" / "mn22-root.json"
            payload = json.loads(target.read_text(encoding="utf-8"))
            self.assertIn("mn22:13.1", payload)
            payload["mn22:13.1"] = "mutilated excerpt"
            target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            result = v05_sources.verify_witnesses(root)
            self.assertEqual(result["counts"]["hashes_ok"], 10)
            self.assertEqual(result["counts"]["evidence_anchors"], 28)
            self.assertEqual(result["counts"]["anchors_ok"], 27)
            broken = next(entry for entry in result["evidence"]
                          if entry["evidence_id"] == "EV-mn22:13.1")
            self.assertIs(broken["verified"], False)
            self.assertTrue(result["errors"], "a broken anchor must be reported")

    def test_build_sources_returns_valid_documents_in_memory(self):
        v05_sources = _load_module("v05_sources")
        docs = v05_sources.build_sources(ROOT)
        self.assertIsInstance(docs, dict)
        self.assertIn("witness-verification.json", docs)
        self.assertIn("source-discovery.json", docs)
        self.check_verification(docs["witness-verification.json"], label="built witness verification")
        self.check_source_discovery(docs["source-discovery.json"], label="built source discovery")


class PlannedModuleImportTests(unittest.TestCase):
    def test_v05_sources_is_importable(self):
        self.assertIsNotNone(_load_module("v05_sources"))

    def test_v05_course_is_importable(self):
        module = _load_module("v05_course")
        self.assertTrue(callable(getattr(module, "build_course_pack", None)),
                        "v05_course.build_course_pack(verification) must be callable")

    def test_v05_is_importable(self):
        module = _load_module("v05")
        self.assertTrue(callable(getattr(module, "build_v05", None)),
                        "v05.build_v05(workspace, root) must be callable")


class V05BuilderInMemoryTests(unittest.TestCase, _VerificationContract,
                              _SourceDiscoveryContract, _CoursePackContract):
    """Call the top-level builder without writing anything to disk."""

    def test_build_v05_returns_valid_payloads(self):
        workspace = Path(os.environ.get("CHENGFO_WORKSPACE", "/Users/ray/Documents")).expanduser()
        if not workspace.is_dir():
            raise unittest.SkipTest(f"workspace fixture not supplied: {workspace}")
        v05_module = _load_module("v05")
        built = v05_module.build_v05(workspace, ROOT)
        self.assertIsInstance(built, dict)
        for name in EXPECTED_GENERATED_FILES:
            self.assertIn(name, built, f"build_v05 did not return {name}")

        self.check_verification(built["witness-verification.json"],
                                label="build_v05 witness-verification.json")
        self.check_source_discovery(built["source-discovery.json"],
                                    label="build_v05 source-discovery.json")
        self.check_course_pack(built["v05-course-pack.json"],
                               built["witness-verification.json"],
                               label="build_v05 v05-course-pack.json")

        truth = built["v05-project-truth-table.json"]
        self.assertIsInstance(truth, dict)
        counts = truth.get("counts")
        self.assertIsInstance(counts, dict, "build_v05 truth table missing counts")
        for key, expected in EXPECTED_TRUTH_COUNTS.items():
            self.assertEqual(counts.get(key), expected, f"build_v05 counts[{key}]")
        overall = truth.get("overall")
        self.assertIsInstance(overall, dict, "build_v05 truth table missing overall")
        self.assertEqual(overall.get("release_decision"), "blocked")
        self.assertIs(overall.get("v05_complete"), False)


class CoursePackBuilderTests(unittest.TestCase, _CoursePackContract):
    """Build the pack in memory with the live verification result."""

    def test_build_course_pack_contract(self):
        v05_sources = _load_module("v05_sources")
        v05_course = _load_module("v05_course")
        verification = v05_sources.verify_witnesses(ROOT)
        pack = v05_course.build_course_pack(verification)
        self.check_course_pack(pack, verification, label="build_course_pack(verification)")

    def test_build_course_pack_fails_closed_on_unverified_evidence(self):
        """With an empty verification universe the pack must not claim success."""
        v05_course = _load_module("v05_course")
        pack = v05_course.build_course_pack({"evidence": [], "witnesses": [], "errors": [],
                                             "counts": {}})
        self.assertIsInstance(pack, dict)
        self.assertNotEqual(pack.get("status"), "limited_internal_drafts_not_accepted",
                            "a pack with no verified evidence must not be reported as validated")
        self.assertTrue(pack.get("issues"),
                        "a pack with no verified evidence must record evidence-join issues")
        for module in pack.get("modules", []):
            self.assertIs(module.get("source_evidence_verified"), False,
                          f"{module.get('module_id')}: unverified evidence must fail closed")
            self.assertIs(module.get("project_rights_cleared"), False)


class GeneratedArtifactTests(unittest.TestCase, _VerificationContract,
                              _SourceDiscoveryContract):
    def test_all_expected_generated_files_are_present_together(self):
        present = [name for name in EXPECTED_GENERATED_FILES if (DATA / name).is_file()]
        if not present:
            raise unittest.SkipTest("no generated v0.5 deepening data present")
        self.assertEqual(set(present), set(EXPECTED_GENERATED_FILES),
                         "generated v0.5 data is incomplete")

    def test_generated_witness_verification(self):
        doc = _load_generated("witness-verification.json")
        self.check_verification(doc, label="data/witness-verification.json")
        v05_sources = _load_module("v05_sources")
        live = v05_sources.verify_witnesses(ROOT)
        self.assertEqual(doc["counts"], live["counts"])
        self.assertEqual(list(doc.get("errors") or []), live["errors"])

    def test_generated_source_discovery(self):
        doc = _load_generated("source-discovery.json")
        self.check_source_discovery(doc, label="data/source-discovery.json")


class GeneratedCoursePackTests(unittest.TestCase, _CoursePackContract):
    def test_generated_course_pack_contract(self):
        verification = _load_generated("witness-verification.json")
        pack = _load_generated("v05-course-pack.json")
        self.check_course_pack(pack, verification, label="data/v05-course-pack.json")


class GeneratedTruthTableTests(unittest.TestCase):
    @staticmethod
    def _flag(truth, key):
        """Read a fail-closed flag from either the top level or ``overall``."""
        if key in truth:
            return truth[key]
        overall = truth.get("overall")
        if isinstance(overall, dict) and key in overall:
            return overall[key]
        return None

    @staticmethod
    def _decision(truth):
        for container in (truth.get("overall"), truth):
            if isinstance(container, dict):
                for key in ("release_decision", "decision"):
                    if key in container:
                        return container[key]
        return None

    def test_generated_truth_table_counts(self):
        truth = _load_generated("v05-project-truth-table.json")
        self.assertIsInstance(truth, dict)
        counts = truth.get("counts")
        self.assertIsInstance(counts, dict, "truth table missing counts")
        for key, expected in EXPECTED_TRUTH_COUNTS.items():
            self.assertEqual(counts.get(key), expected, f"counts[{key}]")
        self.assertEqual(counts.get("modules_total"), 12, "modules_total")
        self.assertEqual(counts.get("modules_accepted_complete"), 0)

    def test_new_limited_drafts_do_not_repeat_old_blocked_fields(self):
        truth = _load_generated("v05-project-truth-table.json")
        rows = {m["module_id"]: m for m in truth.get("modules", [])}
        self.assertEqual(len(rows), 12)
        for mid in ("T1-L2", "T1-L3", "T2-L2", "T2-L3"):
            row = rows[mid]
            self.assertEqual(row["deliverable_state"], "limited_internal_draft_not_for_learners", mid)
            self.assertIsNone(row.get("blocked_source_reason"),
                              f"{mid}: a current limited draft must not carry the old no-draft blocker")
            self.assertEqual(row["dimensions"]["sources"], "limited_internal_source_drafts", mid)
            self.assertEqual(row["dimensions"]["course"], "limited_internal_draft_not_for_learners", mid)
            self.assertFalse(any("尚未形成本模块课程草稿" in b for b in row.get("blockers", [])), mid)
            self.assertTrue(row["source_registry_context"].get("open_requests"),
                            f"{mid}: original M4-4 source request must remain visible")
        still_blocked = {mid for mid, row in rows.items() if row.get("blocked_source_reason")}
        self.assertEqual(still_blocked, {"T3-L2", "T3-L3", "T4-L3"})
        self.assertEqual(sum(1 for r in rows.values() if r["acceptance_status"] == "accepted"), 0)
        tracker = _load_generated("oneshot-module-tracker.json")
        trows = {r["module_id"]: r for r in tracker.get("rows", [])}
        for mid in ("T1-L2", "T1-L3", "T2-L2", "T2-L3"):
            self.assertEqual(trows[mid]["current_local_state"], "limited_internal_draft_not_for_learners", mid)
            self.assertIsNone(trows[mid].get("blocked_source_reason"), mid)
        self.assertEqual({mid for mid, r in trows.items() if r.get("blocked_source_reason")},
                         {"T3-L2", "T3-L3", "T4-L3"})

    def test_limited_draft_docs_do_not_claim_old_current_blocked_fields(self):
        """The four finite-draft docs must match the aligned derived records.

        Historical 0.4 snapshots may still be described as historical, but the
        current-state sections must not tell reviewers that the truth table
        still contains the old no-draft blocker.
        """
        forbidden = {
            "T1-L2": ["需要在审阅时指出的记录不一致",
                      "仍写 `blocked_source_no_course_draft`",
                      "`blocked_source_reason` 仍称“尚未形成本模块课程草稿”"],
            "T1-L3": ["其 `blocked_source_reason` 仍写“尚未形成本模块课程草稿",
                      "truth table 旧 `blocked_source_reason`"],
            "T2-L2": ["另一方面仍保留较早的 `blocked_source_reason`",
                      "旧字段仍写“尚未形成课程草稿 / blocked_source_no_course_draft”"],
            "T2-L3": ["`blocked_source_reason` 仍写“尚未形成本模块课程草稿",
                      "`dimensions.sources` 为 `blocked_source_no_course_draft`"],
        }
        for mid, needles in forbidden.items():
            text = (ROOT / "docs" / "local-completion" / "modules" / f"{mid}.md").read_text(encoding="utf-8")
            for needle in needles:
                self.assertNotIn(needle, text, f"{mid}: stale current-state wording: {needle}")
            self.assertIn("当前记录与历史快照的区分" if mid in ("T1-L2", "T1-L3") else "旧口径残留说明", text, mid)
        # R4/R5/R1/R2 and all real-world gates must still be recorded as open.
        truth = _load_generated("v05-project-truth-table.json")
        rows = {m["module_id"]: m for m in truth.get("modules", [])}
        for mid in ("T1-L2", "T1-L3", "T2-L2", "T2-L3"):
            self.assertTrue(rows[mid]["source_registry_context"].get("open_requests"), mid)
            self.assertFalse(rows[mid].get("acceptance_status") == "accepted", mid)

    def test_generated_truth_table_release_blocked_and_not_complete(self):
        truth = _load_generated("v05-project-truth-table.json")
        self.assertEqual(self._decision(truth), "blocked", "release decision must stay blocked")
        self.assertIs(self._flag(truth, "v05_complete"), False, "v05_complete must be false")
        for key in ("release_authorized", "final_acceptance", "formal_freeze_granted",
                    "accepted", "all_scoped_goals_have_sufficient_evidence"):
            value = self._flag(truth, key)
            if value is not None:
                self.assertIs(value, False, f"{key} must not claim acceptance/authorization")
        status = str(truth.get("status", ""))
        self.assertNotIn("accepted_complete", status)
        self.assertNotIn("release_authorized_true", status)


if __name__ == "__main__":
    unittest.main()
