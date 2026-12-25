import unittest
from pathlib import Path

from tools.state import parse, validate


class StateTests(unittest.TestCase):
    def test_root_schema(self):
        state = parse(Path(".project/state.json").read_bytes())
        validate(state)
        state["tasks"]["T-001"]["done"] = True
        with self.assertRaisesRegex(ValueError, "done"):
            validate(state)

    def test_strict_json(self):
        validate(parse(Path(".project/state.json").read_bytes()))
        for raw in ['{"a":1,"a":1}', '{"tasks":{"id":1,"id":2}}']:
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, "duplicate"):
                parse(raw)

    def test_authority_drift(self):
        for name in ("SPEC.md", "AGENTS.md", "CLAUDE.md", "state.schema.json"):
            state = parse(Path(".project/state.json").read_bytes())
            if name == "SPEC.md":
                state["spec_revision"] = "0" * 64
            else:
                state["governance_revisions"][name] = "0" * 64
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                validate(state)

    def test_graph(self):
        def current():
            return parse(Path(".project/state.json").read_bytes())

        def rejects(state, message):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                validate(state)

        state = current()
        state["milestones"].append(state["milestones"][0])
        rejects(state, "milestone")
        for owner in ("tasks", "milestones"):
            state = current()
            state[owner]["T-001" if owner == "tasks" else 0]["criteria"] = ["FR-001/AC-999"]
            rejects(state, "criterion")
        state = current()
        state["tasks"]["T-001"]["dependencies"] = ["T-999"]
        rejects(state, "dependency")
        state["tasks"]["T-001"]["dependencies"] = ["T-002"]
        rejects(state, "cycle")
        state = current()
        state["active"] = dict(task="T-999", cycle=1, phase="baseline",
                               baseline_revision=None, evidence=[])
        rejects(state, "active")

    def test_evidence_owner(self):
        state = parse(Path(".project/state.json").read_bytes())
        state["tasks"]["T-001"]["evidence"] = state["tasks"]["T-002"]["evidence"]
        with self.assertRaisesRegex(ValueError, "owner"):
            validate(state)

    def test_record_schema(self):
        from unittest.mock import patch

        state = parse(Path(".project/state.json").read_bytes())
        target = Path(state["tasks"]["T-001"]["evidence"][0])
        original = Path.read_bytes
        for field in ("execution", "unexpected"):
            def read(path):
                if path == target.resolve():
                    return original(path).rstrip()[:-1] + b', "unexpected": true}' if field == "unexpected" else original(path).replace(b'"elapsed_ms":', b'"bad":')
                return original(path)

            with patch.object(Path, "read_bytes", read), self.assertRaisesRegex(ValueError, "unexpected|elapsed_ms|bad"):
                validate(state)

    def test_evidence_containment(self):
        from unittest.mock import patch

        state = parse(Path(".project/state.json").read_bytes())
        record = Path(state["tasks"]["T-001"]["evidence"][0])
        output = Path(parse(record.read_bytes())["output_ref"])
        original = Path.resolve
        for target in (record, output):
            def resolve(path, **kwargs):
                return original(Path("SPEC.md") if path == target else path, **kwargs)

            with self.subTest(target=target), patch.object(Path, "resolve", resolve):
                with self.assertRaisesRegex(ValueError, "outside evidence"):
                    validate(state)

    def test_command_result(self):
        import json
        from unittest.mock import patch

        state = parse(Path(".project/state.json").read_bytes())
        original = Path.read_bytes
        for ref in state["tasks"]["T-001"]["evidence"][:3]:
            target = Path(ref).resolve()
            record = parse(target.read_bytes())
            record["actual_result"] = "pass" if record["exit_code"] else "fail"

            def read(path):
                return json.dumps(record) if path == target else original(path)

            with self.subTest(ref=ref), patch.object(Path, "read_bytes", read):
                with self.assertRaisesRegex(ValueError, "exit code"):
                    validate(state)

    def test_phase_order(self):
        for index in range(2, 7):
            state = parse(Path(".project/state.json").read_bytes())
            state["tasks"]["T-001"]["evidence"].pop(index)
            with self.subTest(index=index), self.assertRaisesRegex(ValueError, "phase"):
                validate(state)

    def test_checkpoint(self):
        state = parse(Path(".project/state.json").read_bytes())
        history = state["tasks"]["T-005"]["evidence"]
        state["active"] = dict(task="T-005", cycle=2, phase="green",
                               baseline_revision=parse(Path(history[5]).read_bytes())["revision"],
                               evidence=history[5:7])
        del history[5:]
        state["requirements"]["GOV-001"]["criteria"]["AC-005"]["evidence"] = []
        validate(state)
        for field, value in (("phase", "verify"), ("cycle", 3),
                             ("baseline_revision", "0" * 40), ("evidence", [])):
            invalid = dict(state, active={**state["active"], field: value})
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "checkpoint"):
                validate(invalid)

    def test_claim_requires_relevant_verification(self):
        state = parse(Path(".project/state.json").read_bytes())
        evidence = state["requirements"]["GOV-001"]["criteria"]["AC-002"]["evidence"]
        for ref in (state["tasks"]["T-002"]["evidence"][2],
                    state["tasks"]["T-003"]["evidence"][-1],
                    ".project/evidence/absent.json"):
            evidence[:] = [ref]
            with self.subTest(ref=ref), self.assertRaisesRegex(ValueError, "verification"):
                validate(state)

    def test_decision_schema(self):
        from unittest.mock import patch

        state = parse(Path(".project/state.json").read_bytes())
        validate(state)
        target = Path(".project/decisions/D-001.json").resolve()
        original = Path.read_bytes

        def read(path):
            raw = original(path)
            if path.resolve() == target:
                return raw.rstrip()[:-1] + b', "unexpected": true}'
            return raw

        with patch.object(Path, "read_bytes", read), self.assertRaisesRegex(ValueError, "unexpected"):
            validate(state)

    def test_additional_decision_missing_title(self):
        from unittest.mock import patch

        state = parse(Path(".project/state.json").read_bytes())
        existing = Path(".project/decisions/D-001.json")
        extra = existing.with_name("D-999.json")
        original = Path.read_bytes

        def read(path):
            if path == extra:
                import json
                decision = parse(original(existing))
                del decision["title"]
                decision["id"] = "D-999"
                return json.dumps(decision).encode()
            return original(path)

        with patch.object(Path, "glob", return_value=[existing, extra]), \
                patch.object(Path, "read_bytes", read), \
                self.assertRaisesRegex(ValueError, "title.*required"):
            validate(state)

    def test_decision_identity(self):
        from unittest.mock import patch

        state = parse(Path(".project/state.json").read_bytes())
        existing = Path(".project/decisions/D-001.json")
        extra = existing.with_name("D-999.json")
        original = Path.read_bytes

        def read(path):
            return original(existing if path == extra else path)

        for paths in ([extra], [existing, extra]):
            with self.subTest(paths=paths), \
                    patch.object(Path, "glob", return_value=paths), \
                    patch.object(Path, "read_bytes", read), \
                    self.assertRaisesRegex(ValueError, "D-001.*D-999"):
                validate(state)
