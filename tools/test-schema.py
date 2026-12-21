import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree, copyfile

validator = Path("tools/schema.py").resolve()
with TemporaryDirectory() as directory:
    root = Path(directory)
    copytree(".project", root / ".project")
    for name in ("state.schema.json", "SPEC.md", "AGENTS.md", "CLAUDE.md"):
        copyfile(name, root / name)

    def check(path, original, replacement, message):
        file = root / path
        content = file.read_text()
        assert original in content
        file.write_text(content.replace(original, replacement, 1))
        result = subprocess.run([sys.executable, validator], cwd=root,
                                capture_output=True, text=True)
        file.write_text(content)
        assert result.returncode and message in result.stderr, (path, message, result.stderr)

    check(".project/state.json", '"FR-001": {', '"FR-001": {}, "FR-001": {', "duplicate key")
    check(".project/evidence/T-005-red.json", '"cycle": 1', '"cycle": 1, "cycle": 1', "duplicate key")
