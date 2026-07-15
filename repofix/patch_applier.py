import os
import subprocess
import tempfile


def apply_patch_placeholder(repo_path, patch_text):
    if not patch_text or not patch_text.strip():
        return {
            "success": False,
            "message": "No patch text was provided.",
        }

    if "---" not in patch_text or "+++" not in patch_text:
        return {
            "success": False,
            "message": "The patch does not look like a unified diff.",
        }

    return {
        "success": True,
        "message": (
            "Patch text contains basic unified diff markers. "
            "It was not applied by this check."
        ),
    }


def apply_patch_with_git(repo_path, patch_text):
    if not patch_text or not patch_text.strip():
        return {
            "success": False,
            "message": "No patch text was provided.",
            "stdout": "",
            "stderr": "",
        }

    if "---" not in patch_text or "+++" not in patch_text:
        return {
            "success": False,
            "message": "The patch does not look like a unified diff.",
            "stdout": "",
            "stderr": "",
        }

    if not os.path.exists(repo_path):
        return {
            "success": False,
            "message": "Repository path does not exist.",
            "stdout": "",
            "stderr": "",
        }

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".patch",
        delete=False,
        encoding="utf-8",
    ) as patch_file:
        patch_file.write(patch_text)
        patch_file_path = patch_file.name

    try:
        check_result = subprocess.run(
            ["git", "apply", "--check", patch_file_path],
            cwd=repo_path,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        if check_result.returncode != 0:
            return {
                "success": False,
                "message": "Patch check failed. The patch was not applied.",
                "stdout": check_result.stdout,
                "stderr": check_result.stderr,
            }

        apply_result = subprocess.run(
            ["git", "apply", patch_file_path],
            cwd=repo_path,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        if apply_result.returncode != 0:
            return {
                "success": False,
                "message": "Patch application failed.",
                "stdout": apply_result.stdout,
                "stderr": apply_result.stderr,
            }

        return {
            "success": True,
            "message": "Patch applied successfully to the cloned repository.",
            "stdout": apply_result.stdout,
            "stderr": apply_result.stderr,
        }

    finally:
        if os.path.exists(patch_file_path):
            os.remove(patch_file_path)
