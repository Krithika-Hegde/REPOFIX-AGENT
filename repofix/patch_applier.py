import os
import subprocess
import tempfile
import logging

# Set up file logging
log_file = os.path.join(os.path.dirname(__file__), '..', 'patch_debug.log')
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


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
    logging.info(f"apply_patch_with_git called with repo_path: {repo_path}")
    logging.info(f"Patch text length: {len(patch_text)} characters")

    if not patch_text or not patch_text.strip():
        error_msg = "Patch text is empty"
        logging.error(error_msg)
        print(f"ERROR: {error_msg}")
        return {
            "success": False,
            "message": "No patch text was provided.",
            "stdout": "",
            "stderr": "",
        }

    if "---" not in patch_text or "+++" not in patch_text:
        error_msg = "Patch does not contain unified diff markers (--- or +++)"
        logging.error(error_msg)
        print(f"ERROR: {error_msg}")
        return {
            "success": False,
            "message": "The patch does not look like a unified diff.",
            "stdout": "",
            "stderr": "",
        }

    if not os.path.exists(repo_path):
        error_msg = f"Repository path does not exist: {repo_path}"
        logging.error(error_msg)
        print(f"ERROR: {error_msg}")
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
        newline="",
    ) as patch_file:
        patch_file.write(patch_text)
        patch_file_path = patch_file.name

    try:
        logging.info(f"Starting patch validation for repo: {repo_path}")
        logging.debug(f"Patch file: {patch_file_path}")
        logging.debug(f"Patch content length: {len(patch_text)} bytes")

        check_result = subprocess.run(
            ["git", "apply", "--check", patch_file_path],
            cwd=repo_path,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        logging.debug(f"Git apply --check return code: {check_result.returncode}")
        logging.debug(f"Git apply --check stdout: {check_result.stdout}")
        logging.debug(f"Git apply --check stderr: {check_result.stderr}")

        if check_result.returncode != 0:
            error_msg = f"Patch check failed with error: {check_result.stderr}"
            logging.error(error_msg)
            print(f"ERROR: {error_msg}")
            return {
                "success": False,
                "message": "Patch check failed. The patch was not applied.",
                "stdout": check_result.stdout,
                "stderr": check_result.stderr,
            }

        success_msg = "Patch check passed! Now applying patch..."
        logging.info(success_msg)
        print(f"INFO: {success_msg}")

        apply_result = subprocess.run(
            ["git", "apply", patch_file_path],
            cwd=repo_path,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        logging.debug(f"Git apply return code: {apply_result.returncode}")
        logging.debug(f"Git apply stdout: {apply_result.stdout}")
        logging.debug(f"Git apply stderr: {apply_result.stderr}")
        print(f"DEBUG: Git apply return code: {apply_result.returncode}")

        if apply_result.returncode != 0:
            error_msg = f"Patch application failed: {apply_result.stderr}"
            logging.error(error_msg)
            print(f"ERROR: {error_msg}")
            return {
                "success": False,
                "message": "Patch application failed.",
                "stdout": apply_result.stdout,
                "stderr": apply_result.stderr,
            }

        success_msg = "Patch applied successfully!"
        logging.info(success_msg)
        print(f"SUCCESS: {success_msg}")
        return {
            "success": True,
            "message": "Patch applied successfully to the cloned repository.",
            "stdout": apply_result.stdout,
            "stderr": apply_result.stderr,
        }

    finally:
        if os.path.exists(patch_file_path):
            os.remove(patch_file_path)
