import os
import uuid
from git import Repo


def clone_repo(repo_url):
    run_id = str(uuid.uuid4())[:8]

    runs_folder = "runs"
    clone_path = os.path.join(runs_folder, run_id)

    os.makedirs(runs_folder, exist_ok=True)

    Repo.clone_from(repo_url, clone_path)

    return clone_path