import subprocess
import sys


def run_pytest(repo_path):
    install_command = [sys.executable, "-m", "pip", "install", "-e", "."]

    install_result = subprocess.run(
        install_command,
        cwd=repo_path,
        capture_output=True,
        text=True,
        timeout=180,
    )

    if install_result.returncode != 0:
        return {
            "return_code": install_result.returncode,
            "stdout": install_result.stdout,
            "stderr": install_result.stderr,
            "passed": False,
        }

    test_command = [sys.executable, "-m", "pytest"]

    test_result = subprocess.run(
        test_command,
        cwd=repo_path,
        capture_output=True,
        text=True,
        timeout=180,
    )

    return {
        "return_code": test_result.returncode,
        "stdout": test_result.stdout,
        "stderr": test_result.stderr,
        "passed": test_result.returncode == 0,
    }