import streamlit as st
from repofix.github_client import fetch_issue_with_comments
from repofix.repo_cloner import clone_repo
from repofix.code_indexer import find_python_files
from repofix.file_retriever import find_relevant_files
from repofix.issue_summarizer import summarize_issue
from repofix.repair_planner import create_repair_plan
from repofix.patch_generator import generate_patch_preview
from repofix.prompt_builder import build_patch_prompt
from repofix.llm_client import generate_patch_with_llm
from repofix.patch_applier import apply_patch_placeholder, apply_patch_with_git
from repofix.git_utils import get_git_status, get_git_diff
from repofix.test_runner import run_pytest
from repofix.docker_test_runner import run_pytest_in_docker
from repofix.docker_utils import check_docker_available
from repofix.failure_analyzer import analyze_failure
from repofix.retry_manager import extract_failure_context, build_retry_prompt, should_retry
from repofix.pr_manager import create_pr_workflow
st.title("RepoFix Agent")

st.write("Autonomous GitHub Bug-Fixing Agent for Python repositories")

repo_url = st.text_input("GitHub repo URL")
issue_number = st.text_input("GitHub issue number")

if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False

if st.button("Start"):
    try:
        issue_data = fetch_issue_with_comments(repo_url, issue_number)
        issue = issue_data["issue"]
        comments = issue_data["comments"]
        issue_summary = summarize_issue(issue, comments)

        clone_path = clone_repo(repo_url)
        python_files = find_python_files(clone_path)
        #improve find_relevant_files to return a list of tuples (file_path, score) for better scoring and ranking
        relevant_files = find_relevant_files(issue, python_files)
        #create a repair plan based on the issue summary and relevant files
        repair_plan = create_repair_plan(issue_summary, relevant_files)

        patch_preview = generate_patch_preview(
            issue_summary,
            repair_plan,
            relevant_files,
        )

        patch_prompt = build_patch_prompt(
            issue_summary,
            repair_plan,
            relevant_files,
        )

        st.session_state.issue = issue
        st.session_state.comments = comments
        st.session_state.issue_summary = issue_summary
        st.session_state.clone_path = clone_path
        st.session_state.python_files = python_files
        st.session_state.relevant_files = relevant_files
        st.session_state.repair_plan = repair_plan
        st.session_state.patch_preview = patch_preview
        st.session_state.patch_prompt = patch_prompt
        st.session_state.repo_url = repo_url
        st.session_state.issue_number = issue_number
        st.session_state.analysis_done = True

        if "generated_patch" in st.session_state:
            del st.session_state.generated_patch

        if "patch_apply_result" in st.session_state:
            del st.session_state.patch_apply_result

        if "validation_result" in st.session_state:
            del st.session_state.validation_result

    except Exception as error:
        st.error("Something went wrong.")
        st.write("Reason:", error)

if st.session_state.analysis_done:
    issue = st.session_state.issue
    comments = st.session_state.comments
    issue_summary = st.session_state.issue_summary
    clone_path = st.session_state.clone_path
    python_files = st.session_state.python_files
    relevant_files = st.session_state.relevant_files
    repair_plan = st.session_state.repair_plan
    patch_preview = st.session_state.patch_preview
    patch_prompt = st.session_state.patch_prompt

    st.success("Analysis complete!")

    st.subheader("Run Summary")
    st.write("Repo URL:", st.session_state.repo_url)
    st.write("Issue Number:", st.session_state.issue_number)
    st.write("Clone Path:", clone_path)
    st.write("Python Files Found:", len(python_files))
    st.write("Relevant Files Found:", len(relevant_files))

    st.subheader("GitHub Issue")
    st.write("Title:", issue["title"])
    st.write("Body:", issue["body"])
    st.write("Labels:", issue["labels"])
    st.write("URL:", issue["url"])

    # Combined Issue Analysis Section
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Comments")
        st.write(f"Found {len(comments)} comment(s)")
        with st.expander("Show comments"):
            if comments:
                for comment in comments:
                    st.write("**User:**", comment["user"])
                    st.write(comment["body"])
                    st.write("URL:", comment["url"])
                    st.divider()
            else:
                st.write("No comments found.")

    with col2:
        st.subheader("Summary")
        with st.expander("Show issue summary", expanded=True):
            st.text(issue_summary)

    st.subheader("Repair Plan")

    with st.expander("Show repair plan"):
        st.text(repair_plan)

    st.subheader("AI Patch Prompt")

    with st.expander("Show AI patch prompt"):
        st.text(patch_prompt)

    st.subheader("Generate Patch")

    if st.button("Generate patch"):
        for state_key in (
            "generated_patch",
            "patch_apply_result",
            "validation_result",
            "retry_attempt",
        ):
            if state_key in st.session_state:
                del st.session_state[state_key]

        try:
            with st.spinner("Generating patch with HuggingFace..."):
                generated_patch = generate_patch_with_llm(
                    patch_prompt,
                    repo_path=clone_path,
                )

            st.session_state.generated_patch = generated_patch
            st.success("Patch generated successfully.")

        except ValueError as error:
            st.error("Patch validation failed.")
            st.write("Details:", str(error))
        except RuntimeError as error:
            st.error("Patch generation API error.")
            st.write("Details:", str(error))
        except Exception as error:
            st.error("Patch generation failed unexpectedly.")
            st.write("Details:", str(error))

    if "generated_patch" in st.session_state:
        st.subheader("Patch Preview")

        with st.expander("Show generated patch", expanded=True):
            st.code(st.session_state.generated_patch, language="diff")

        st.subheader("Apply Patch")

        col_apply_1, col_apply_2 = st.columns(2)

        with col_apply_1:
            if st.button("Check patch text"):
                patch_result = apply_patch_placeholder(
                    clone_path,
                    st.session_state.generated_patch,
                )
                st.session_state.patch_apply_result = patch_result

        with col_apply_2:
            if st.button("Apply patch with Git"):
                patch_result = apply_patch_with_git(
                    clone_path,
                    st.session_state.generated_patch,
                )
                st.session_state.patch_apply_result = patch_result

                if "validation_result" in st.session_state:
                    del st.session_state.validation_result

        if "patch_apply_result" in st.session_state:
            patch_result = st.session_state.patch_apply_result

            if patch_result["success"]:
                st.success(patch_result["message"])

                git_status = get_git_status(clone_path)

                st.subheader("Changed Files")

                if git_status["success"]:
                    st.code(git_status["status"])
                else:
                    st.error("Could not read Git status.")
                    st.text(git_status["error"])

                git_diff = get_git_diff(clone_path)

                st.subheader("Git Diff")

                if git_diff["success"]:
                    with st.expander("Show Git diff"):
                        st.code(git_diff["diff"], language="diff")
                else:
                    st.error("Could not read Git diff.")
                    st.text(git_diff["error"])

                st.subheader("Validate Applied Patch")

                if st.button("Run Docker tests after patch"):
                    docker_check = check_docker_available()

                    if not docker_check["available"]:
                        st.error(docker_check["message"])

                        with st.expander("Show Docker check details"):
                            st.text("STDOUT:")
                            st.text(docker_check["stdout"] or "No stdout output.")
                            st.text("STDERR:")
                            st.text(docker_check["stderr"] or "No stderr output.")

                    else:
                        st.success(docker_check["message"])

                        with st.spinner("Running Docker tests after patch..."):
                            validation_result = run_pytest_in_docker(clone_path)

                        st.session_state.validation_result = validation_result

                if "validation_result" in st.session_state:
                    validation_result = st.session_state.validation_result

                    if validation_result["passed"]:
                        st.success("Patch validation passed! ✅")

                        # PR Creation Section
                        st.subheader("Create Pull Request")

                        col_pr_1, col_pr_2 = st.columns(2)

                        with col_pr_1:
                            if st.button("📝 Create Pull Request"):
                                with st.spinner("Creating PR..."):
                                    try:
                                        pr_results = create_pr_workflow(
                                            clone_path,
                                            st.session_state.repo_url,
                                            issue["title"],
                                            st.session_state.issue_number,
                                        )

                                        # Check each step
                                        if not pr_results["branch"]["success"]:
                                            st.error("Failed to create branch")
                                            st.write(pr_results["branch"]["error"])
                                        elif not pr_results["commit"]["success"]:
                                            st.error("Failed to commit changes")
                                            st.write(pr_results["commit"]["error"])
                                        elif not pr_results["push"]["success"]:
                                            st.error("Failed to push branch")
                                            st.write(pr_results["push"]["error"])
                                            if pr_results["push"].get("needs_auth"):
                                                st.info(
                                                    "💡 You need a GitHub token. "
                                                    "Add GITHUB_TOKEN to your .env file"
                                                )
                                        elif not pr_results["pr"]["success"]:
                                            st.error("Failed to open PR on GitHub")
                                            st.write(pr_results["pr"]["error"])
                                            if pr_results["pr"].get("needs_auth"):
                                                st.info(
                                                    "💡 You need a GitHub token. "
                                                    "Add GITHUB_TOKEN to your .env file"
                                                )
                                        else:
                                            st.success("Pull Request created! 🎉")
                                            pr_url = pr_results["pr"]["pr_url"]
                                            pr_number = pr_results["pr"]["pr_number"]
                                            st.write(f"PR #{pr_number}: {pr_url}")
                                            st.session_state.pr_created = True

                                    except Exception as error:
                                        st.error("Unexpected error creating PR")
                                        st.write(str(error))

                        with col_pr_2:
                            st.info(
                                "Creates a feature branch, commits the patch, "
                                "pushes to GitHub, and opens a PR."
                            )

                    else:
                        st.error("Patch validation failed.")

                        # Debug: Show validation result details
                        with st.expander("Debug: Validation Result Details"):
                            st.write("Return code:", validation_result.get("return_code"))
                            st.write("Passed:", validation_result.get("passed"))
                            st.write("Stderr:", validation_result.get("stderr", ""))
                            st.write("Full result:", validation_result)

                        validation_failure_analysis = analyze_failure(validation_result)

                        with st.expander("Show validation failure analysis"):
                            st.text(validation_failure_analysis)

                        # Retry Loop Logic
                        if "retry_attempt" not in st.session_state:
                            st.session_state.retry_attempt = 1
                        else:
                            st.session_state.retry_attempt += 1

                        max_attempts = 3
                        current_attempt = st.session_state.retry_attempt

                        if should_retry(current_attempt, max_attempts):
                            st.warning(
                                f"⚠️ Retry attempt {current_attempt}/{max_attempts-1}"
                            )

                            if st.button("🔄 Regenerate patch with failure context"):
                                try:
                                    # Extract failure context
                                    failure_context = extract_failure_context(
                                        validation_result.get("stdout", ""),
                                        validation_result.get("stderr", ""),
                                    )

                                    # Build updated prompt with failure info
                                    updated_repair_plan = build_retry_prompt(
                                        repair_plan,
                                        failure_context,
                                        current_attempt,
                                    )

                                    # Generate new patch
                                    with st.spinner(
                                        f"Generating new patch (attempt {current_attempt})..."
                                    ):
                                        new_patch = generate_patch_with_llm(
                                            updated_repair_plan,
                                            repo_path=clone_path,
                                        )

                                    if not new_patch or not new_patch.strip():
                                        st.error("Failed to generate patch - patch is empty")
                                    else:
                                        st.session_state.generated_patch = new_patch
                                        st.session_state.patch_apply_result = None
                                        st.session_state.validation_result = None
                                        st.success(f"New patch generated! Try applying it again.")
                                        st.rerun()

                                except Exception as error:
                                    st.error("Failed to generate retry patch.")
                                    st.write("Error:", str(error))
                        else:
                            st.error(
                                f"❌ Max retry attempts ({max_attempts-1}) reached. "
                                "The patch could not be fixed automatically."
                            )

                    st.write("Return code:", validation_result["return_code"])

                    with st.expander("Show validation pytest output"):
                        st.text(validation_result["stdout"])

                    with st.expander("Show validation pytest errors"):
                        st.text(validation_result["stderr"])

            else:
                st.error(patch_result["message"])

            if "stdout" in patch_result:
                with st.expander("Show patch apply stdout"):
                    st.text(patch_result["stdout"] or "No stdout output.")

            if "stderr" in patch_result:
                with st.expander("Show patch apply stderr"):
                    st.text(patch_result["stderr"] or "No stderr output.")

    st.subheader("Repository Cloned")
    st.write("Repo cloned to:")
    st.code(clone_path)

    st.subheader("Python Files Found")
    st.write(f"Found {len(python_files)} Python files.")

    with st.expander("Show first 20 Python files"):
        for file in python_files[:20]:
            st.write(file)

    st.subheader("Relevant Files")
    st.write("Top files that may be related to the issue:")

    for file, score in relevant_files:
        with st.expander(f"{file} — score: {score}"):
            try:
                with open(file, "r", encoding="utf-8") as f:
                    content = f.read()

                st.code(content, language="python")

            except Exception as error:
                st.write("Could not read file.")
                st.write(error)

    st.subheader("Run Tests")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Run pytest locally"):
            with st.spinner("Running local pytest..."):
                test_result = run_pytest(clone_path)

            if test_result["passed"]:
                st.success("Local tests passed!")
            else:
                st.error("Local tests failed.")
                st.info(
                    "This means pytest ran locally, but the cloned repository's tests failed. "
                    "That can happen if dependencies or setup are missing."
                )

                failure_analysis = analyze_failure(test_result)

                with st.expander("Show local failure analysis"):
                    st.text(failure_analysis)

            st.write("Return code:", test_result["return_code"])

            with st.expander("Show local pytest output"):
                st.text(test_result["stdout"])

            with st.expander("Show local pytest errors"):
                st.text(test_result["stderr"])

    with col2:
        if st.button("Run pytest in Docker"):
            docker_check = check_docker_available()

            if not docker_check["available"]:
                st.error(docker_check["message"])

                with st.expander("Show Docker check details"):
                    st.text("STDOUT:")
                    st.text(docker_check["stdout"] or "No stdout output.")
                    st.text("STDERR:")
                    st.text(docker_check["stderr"] or "No stderr output.")

            else:
                st.success(docker_check["message"])

                with st.spinner("Running pytest in Docker..."):
                    docker_result = run_pytest_in_docker(clone_path)

                if docker_result["passed"]:
                    st.success("Docker tests passed!")
                else:
                    st.error("Docker tests failed.")
                    st.info(
                        "This means pytest ran inside Docker, but the cloned repository's tests failed. "
                        "That can happen if the repo needs extra dependencies, special setup, or has failing tests already."
                    )

                    docker_failure_analysis = analyze_failure(docker_result)

                    with st.expander("Show Docker failure analysis"):
                        st.text(docker_failure_analysis)

                st.write("Return code:", docker_result["return_code"])

                with st.expander("Show Docker pytest output"):
                    st.text(docker_result["stdout"])

                with st.expander("Show Docker pytest errors"):
                    st.text(docker_result["stderr"])
