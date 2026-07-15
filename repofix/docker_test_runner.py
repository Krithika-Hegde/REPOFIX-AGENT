import os
import subprocess


def run_pytest_in_docker(repo_path):
    absolute_repo_path = os.path.abspath(repo_path)

    command = [
        "docker",
        "run",
        "--rm",
        "-v",
        f"{absolute_repo_path}:/app",
        "-w",
        "/app",
        "python:3.11",
        "bash",
        "-c",
        "pip install -e . pytest && python -m pytest",
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=300,
        )

        stdout = result.stdout or "No stdout output."
        stderr = result.stderr or "No stderr output."

        return {
            "return_code": result.returncode,
            "stdout": stdout,
            "stderr": stderr,
            "passed": result.returncode == 0,
        }

    except subprocess.TimeoutExpired:
        return {
            "return_code": -1,
            "stdout": "No stdout output.",
            "stderr": "Docker test run timed out after 300 seconds.",
            "passed": False,
        }

    except Exception as error:
        return {
            "return_code": -1,
            "stdout": "No stdout output.",
            "stderr": f"Docker test runner crashed: {error}",
            "passed": False,
        }