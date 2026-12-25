import json
import unittest
from pathlib import Path

from tools.state import validate


class StateTests(unittest.TestCase):
    def test_root_schema(self):
        state = json.loads(Path(".project/state.json").read_bytes())
        validate(state)
        state["tasks"]["T-001"]["done"] = True
        with self.assertRaisesRegex(ValueError, "done"):
            validate(state)
