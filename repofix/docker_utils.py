import subprocess


def check_docker_available():
    try:
        result = subprocess.run(
            ["docker", "version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )

        if result.returncode == 0:
            return {
                "available": True,
                "message": "Docker is available and running.",
                "stdout": result.stdout,
                "stderr": result.stderr,
            }

        return {
            "available": False,
            "message": "Docker is installed, but Docker Desktop may not be running.",
            "stdout": result.stdout,
            "stderr": result.stderr,
        }

    except FileNotFoundError:
        return {
            "available": False,
            "message": "Docker is not installed or not found in PATH.",
            "stdout": "",
            "stderr": "",
        }

    except subprocess.TimeoutExpired:
        return {
            "available": False,
            "message": "Docker check timed out. Docker Desktop may be starting or stuck.",
            "stdout": "",
            "stderr": "",
        }

    except Exception as error:
        return {
            "available": False,
            "message": f"Docker check failed: {error}",
            "stdout": "",
            "stderr": "",
        }