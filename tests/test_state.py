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
