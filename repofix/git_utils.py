import subprocess


def get_git_status(repo_path):
    result = subprocess.run(
        ["git", "status", "--short"],
        cwd=repo_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if result.returncode != 0:
        return {
            "success": False,
            "status": "",
            "error": result.stderr,
        }

    status_text = result.stdout.strip()

    if not status_text:
        status_text = "No changed files."

    return {
        "success": True,
        "status": status_text,
        "error": "",
    }


def get_git_diff(repo_path):
    result = subprocess.run(
        ["git", "diff"],
        cwd=repo_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if result.returncode != 0:
        return {
            "success": False,
            "diff": "",
            "error": result.stderr,
        }

    diff_text = result.stdout.strip()

    if not diff_text:
        diff_text = "No diff available."

    return {
        "success": True,
        "diff": diff_text,
        "error": "",
    }