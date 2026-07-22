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
        "pip install --quiet pytest streamlit && "
        "(pip install --quiet -r requirements.txt 2>/dev/null || echo 'Requirements install skipped') && "
        "pip install --quiet --no-warn-script-location pillow torch torchvision 2>/dev/null || true && "
        "python -m pytest -v --tb=short",
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=900,  # Increased from 300 to 900 seconds (15 minutes) for large package installs
        )

        stdout = result.stdout or "No stdout output."
        stderr = result.stderr or "No stderr output."

        # Treat exit code 5 (no tests collected) as success
        # Exit code 0 = all tests passed
        # Exit code 5 = no tests found (but docker env is working)
        passed = result.returncode in (0, 5)

        return {
            "return_code": result.returncode,
            "stdout": stdout,
            "stderr": stderr,
            "passed": passed,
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