import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator


class SchemaTests(unittest.TestCase):
    def test_authoritative_schema(self):
        Draft202012Validator.check_schema(json.loads(Path("state.schema.json").read_bytes()))
