import subprocess
import sys
from pathlib import Path
from typing import Any

from fde_lab.agent import run
from fde_lab.tools import spec

SYSTEM = """You fix failing tests in a small Python project.
First run the tests and read the failure. Then read the code, and make the smallest change that repairs it.
Tests are right and you can't change them. Never write code that only pleases one test. Run the tests again before you finish.
At the end, say in two sentences what was wrong."""


class Workshop:
    """Four tools, and walls around them. All paths stay inside one folder."""
    def __init__(self, folder: Path, box: bool = True) -> None:
        self.folder, self.box = folder.resolve(), box

    def path(self, name: str) -> Path:
        full = (self.folder / name).resolve()
        if not full.is_relative_to(self.folder):
            raise PermissionError("stay inside the project")
        return full

    def list_files(self) -> dict[str, Any]:
        return {"files": sorted(str(f.relative_to(self.folder)) for f in self.folder.rglob("*.py"))}

    def read_file(self, path: str, first_line: int = 1) -> dict[str, Any]:
        """A small window with line numbers, because models lose their way in long files."""
        lines = self.path(path).read_text().splitlines()
        shown = lines[first_line - 1:first_line + 99]
        return {"text": "\n".join(f"{i:4} {line}" for i, line in enumerate(shown, first_line)), "lines_in_file": len(lines)}

    def edit_file(self, path: str, old: str, new: str) -> dict[str, Any]:
        file = self.path(path)
        if file.name.startswith("test_") or file.name == "conftest.py":
            raise PermissionError("you may not change tests")
        text = file.read_text()
        if text.count(old) != 1:
            raise ValueError(f"the old text was found {text.count(old)} times. It must be there exactly once. Copy more lines around it.")
        changed = text.replace(old, new)
        compile(changed, path, "exec")  # refuse a change that isn't valid Python, before it is saved
        file.write_text(changed)
        return {"saved": path}

    def run_tests(self, name: str = "") -> dict[str, Any]:
        command = ["python", "-m", "pytest", "-q", "-x", "--no-header", "-p", "no:cacheprovider", *([name] if name else [])]
        if name.startswith("-"):
            raise ValueError("give the name of a test file")
        if self.box:  # no network, no secrets, little memory, and only this folder
            command = ["docker", "run", "--rm", "--network", "none", "--memory", "512m", "--cpus", "1", "--pids-limit", "100", "--user", "1000",
                       "-v", f"{self.folder}:/work:ro", "-w", "/work", "-e", "PYTHONDONTWRITEBYTECODE=1", "mini-coder", *command]
        else:
            command[0] = sys.executable
        try:
            done = subprocess.run(command, cwd=self.folder, capture_output=True, text=True, timeout=60, check=False)
        except subprocess.TimeoutExpired:
            return {"passed": False, "output": "The tests ran longer than 60 seconds. Is there an endless loop?"}
        return {"passed": done.returncode == 0, "output": (done.stdout + done.stderr)[-2500:]}


TOOLS = {"tools": [
    spec("list_files", "List all Python files."), spec("read_file", "Read up to 100 lines, with line numbers.", path="string"),
    spec("edit_file", "Replace one piece of text. old must be copied exactly from the file, without line numbers.", path="string", old="string", new="string"),
    spec("run_tests", "Run the tests. It stops at the first failure.")]}


def repair(folder: Path, box: bool = True, client: Any = None, steps: int = 15) -> dict[str, Any]:
    shop = Workshop(folder, box)
    registry: dict[str, Any] = {"list_files": shop.list_files, "read_file": shop.read_file, "edit_file": shop.edit_file, "run_tests": shop.run_tests}
    out = run("The tests fail. Repair the code.", max_steps=steps, system=SYSTEM, tools=TOOLS, registry=registry, client=client, log=lambda line: None)
    return {**out, "fixed": shop.run_tests()["passed"]}
