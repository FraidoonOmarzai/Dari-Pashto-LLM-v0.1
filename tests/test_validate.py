import subprocess
import sys


def test_datasets_validate():
    result = subprocess.run(
        [sys.executable, "datasets/validate.py"], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr
