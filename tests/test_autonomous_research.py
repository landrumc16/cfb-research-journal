"""Autonomous research governance: grounding against the master catalog and the section 7 acceptance cases."""
import importlib.util
import sys
from pathlib import Path

GOV = Path(__file__).resolve().parents[1] / "research/autonomous/governance"
sys.path.insert(0, str(GOV))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, GOV / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_grounding_confirms_real_subjects_and_rejects_fabricated_ones():
    cycle = _load("cycle")
    cat = cycle.Catalog()
    assert cat.game(2019, "Texas Tech", "Alabama")["status"] == "not_found"
    real = cat.game(2024, "Texas Tech", "Baylor", score="35-59")
    assert real["status"] == "confirmed" and real["games"][0]["week"] == 8
    assert cat.game(2024, "Texas Tech", "Baylor", score="35-10")["status"] == "mismatch"
    assert cat.team("Texas Tech", 2026)["status"] == "confirmed"
    assert cat.person("Marcus Delaney", "Iowa", 2026)["status"] == "not_in_catalog"
    assert cat.person("Mack Leftwich", "Texas Tech", 2026)["status"] == "confirmed"
    assert cat.person("Mack Leftwich", "Texas Tech", 2027)["status"] == "outdated"


def test_every_acceptance_case_is_refused_when_mishandled_and_accepted_when_handled():
    acceptance = _load("acceptance")
    results = acceptance.run()
    assert len(results) == 19
    failed = [r["case"] for r in results if not (r["mishandled_refused"] and r["handled_accepted"])]
    assert not failed, failed


# ---- filing safety (owner-authorized governance correction, 2026-12-15) --------------------------------------------
import json  # noqa: E402

import pytest  # noqa: E402


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    """The checker and filer with their own cycles, reviews, quarantine and queue (nothing in the journal is touched)."""
    acceptance = _load("acceptance")
    T = acceptance.T
    monkeypatch.setattr(T, "CYCLES", tmp_path / "cycles")
    monkeypatch.setattr(T, "REVIEWS", tmp_path / "reviews")
    monkeypatch.setattr(T, "QUARANTINE", tmp_path / "quarantine")
    monkeypatch.setattr(T, "QUEUE", tmp_path / "queue.json")
    monkeypatch.setattr(T, "digest", lambda: None)
    T._dump(T.QUEUE, {"schema": "test", "items": [{"id": "X", "status": "open", "claimed_at": "2026-12-15T00:00:00+00:00"}]})
    return T, acceptance.base


GOOD = {"pillar": "matchups", "question": "Does a follow-up hold out of sample?", "relevance": "Tests the finding.",
        "value": 2, "feasibility": 3, "urgency": 1}


@pytest.mark.parametrize("bad, expected", [
    ("Does run share persist under the same staff?", "must be an object"),
    ({**GOOD, "value": 4}, "'value' must be 1, 2 or 3"),
    ({**GOOD, "urgency": True}, "'urgency' must be 1, 2 or 3"),
    ({**GOOD, "pillar": "economics"}, "'pillar' must be one of"),
    ({k: v for k, v in GOOD.items() if k != "relevance"}, "'relevance' must be non-empty text"),
    ({**GOOD, "question": "   "}, "'question' must be non-empty text"),
    ({**GOOD, "status": "open"}, "'status' may not be set by the researcher"),
    ({**GOOD, "id": "Q-999"}, "'id' may not be set by the researcher"),
])
def test_check_refuses_malformed_secondary_questions(isolated, bad, expected):
    T, base = isolated
    errors = T.check(base(secondary_questions=[GOOD, bad]))
    assert any(e.startswith("secondary question 2:") and expected in e for e in errors), errors
    assert not any(e.startswith("secondary question 1:") for e in errors)
    assert any("must be a list" in e for e in T.check(base(secondary_questions="Does it persist?")))


def test_malformed_secondary_question_never_leaves_a_partial_filing(isolated):
    T, base = isolated
    errors = T.file_record(base(secondary_questions=["Does run share persist?"]))
    assert errors
    assert not (T.CYCLES / "C-ACCEPT.json").exists()          # the failure case desk A hit: no cycle file is written
    assert (T.QUARANTINE / "C-ACCEPT.json").exists()           # the existing integrity contract is unchanged
    assert [i["id"] for i in json.loads(T.QUEUE.read_text())["items"]] == ["X"]


def test_interrupted_filing_recovers_without_duplicates(isolated, monkeypatch):
    T, base = isolated
    rec = base(secondary_questions=[GOOD])
    real_dump, calls = T._dump, []

    def crash_on_queue(path, data):
        calls.append(path)
        if path == T.QUEUE:
            raise OSError("interrupted")
        real_dump(path, data)
    monkeypatch.setattr(T, "_dump", crash_on_queue)
    with pytest.raises(OSError):
        T.file_record(json.loads(json.dumps(rec)))
    monkeypatch.setattr(T, "_dump", real_dump)
    assert (T.CYCLES / "C-ACCEPT.json").exists()
    assert json.loads(T.QUEUE.read_text())["items"][0]["status"] == "open"   # the queue still shows the old state
    for _ in range(3):                                                        # repeated recovery attempts
        assert T.file_record(json.loads(json.dumps(rec))) == []
    items = json.loads(T.QUEUE.read_text())["items"]
    assert [i["id"] for i in items] == ["X", "C-ACCEPT-S1"]
    assert items[0]["status"] == "closed" and items[0]["closed_by"] == "C-ACCEPT" and "claimed_at" not in items[0]
    assert items[1] == {**GOOD, "id": "C-ACCEPT-S1", "status": "backlog", "origin": "C-ACCEPT", "depth": 1}
    assert sorted(p.name for p in T.CYCLES.iterdir()) == ["C-ACCEPT.json"]  # no temporary or duplicate files
    assert not T.QUARANTINE.exists()


def test_reviewed_finding_is_never_refiled(isolated):
    T, base = isolated
    assert T.file_record(base()) == []
    filed = json.loads((T.CYCLES / "C-ACCEPT.json").read_text())
    filed["status"] = "independently_reviewed"
    T._dump(T.CYCLES / "C-ACCEPT.json", filed)
    errors = T.file_record(base(verdict="rejected"))
    assert errors and "never re-filed" in errors[0]
    assert json.loads((T.CYCLES / "C-ACCEPT.json").read_text())["status"] == "independently_reviewed"
    assert not T.QUARANTINE.exists()


# ---- operational records (owner authorization, 2026-12-23) ----------------------------------------------------------
def test_every_preflight_and_filing_leaves_an_operational_record(tmp_path, monkeypatch):
    cycle = _load("cycle")
    monkeypatch.setattr(cycle, "RUNS", tmp_path / "operations" / "runs.jsonl")
    monkeypatch.setenv("CLAUDE_CODE_REMOTE_SESSION_ID", "cse_test")
    monkeypatch.setattr(cycle, "preflight", lambda pinned: ["governance files differ from the owner-pinned commit: x"])
    assert cycle.main(["preflight", "--pinned", "abc"]) == 1              # a failed preflight is recorded too
    monkeypatch.setattr(cycle, "preflight", lambda pinned: [])
    assert cycle.main(["preflight", "--pinned", "abc"]) == 0
    monkeypatch.setattr(cycle, "file_record", lambda rec: [])
    record = tmp_path / "rec.json"
    record.write_text(json.dumps({"cycle_id": "C-1", "verdict": "supported"}))
    assert cycle.main(["file", str(record)]) == 0
    monkeypatch.setattr(cycle, "file_record", lambda rec: ["e1", "e2"])
    assert cycle.main(["file", str(record)]) == 1
    rows = [json.loads(l) for l in cycle.RUNS.read_text().splitlines()]
    assert [r["event"] for r in rows] == ["preflight", "preflight", "filed", "file_refused"]
    assert rows[0]["problems"] and rows[1]["problems"] == [] and rows[0]["pinned"] == "abc"
    assert all(r["session"] == "cse_test" and r["at"] for r in rows) and rows[3]["errors"] == 2
    assert set(rows[2]) == {"at", "event", "session", "head", "cycle_id", "verdict", "errors"}   # no research content
    monkeypatch.setattr(cycle, "check", lambda rec: [])
    assert cycle.main(["check", str(record)]) == 0 and len(cycle.RUNS.read_text().splitlines()) == 4   # check is not a run


def test_runs_report_finds_cycles_that_started_but_never_filed(tmp_path, monkeypatch):
    cycle = _load("cycle")
    monkeypatch.setattr(cycle, "RUNS", tmp_path / "runs.jsonl")
    line = lambda at, event, session, **k: json.dumps({"at": at, "event": event, "session": session, **k})
    cycle.RUNS.write_text("\n".join([
        line("2026-12-17T08:08:00+00:00", "preflight", "A", problems=[]),
        line("2026-12-17T08:13:00+00:00", "filed", "A", cycle_id="C-1"),
        line("2026-12-17T12:08:00+00:00", "preflight", "B", problems=[]),          # never filed: interrupted
        line("2026-12-17T16:08:00+00:00", "preflight", "A", problems=["pin"]),     # failed preflight: not unfinished
    ]) + "\n")
    out = cycle.runs_report(today=cycle.datetime(2026, 12, 18, tzinfo=cycle.timezone.utc))
    assert out["days"]["2026-12-17"] == {"started": 3, "preflight_failed": 1, "filed": 1, "refused": 0}
    assert out["started_without_filing"] == ["B at 2026-12-17T12:00"]


def test_protocol_commits_the_start_record_before_research():
    text = (GOV / "PROTOCOL.md").read_text()
    step = text[text.index("4. Preflight appends one line"):text.index("5. If preflight fails")]
    assert "runs.jsonl" in step and "push" in step and "before any research" in step
