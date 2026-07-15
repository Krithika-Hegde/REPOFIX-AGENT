def build_patch_prompt(issue_summary, repair_plan, relevant_files):
    prompt_parts = []

    prompt_parts.append("You are RepoFix Agent.")
    prompt_parts.append(
        "Your job is to fix a Python bug from a GitHub issue by generating a unified diff patch."
    )

    prompt_parts.append("")
    prompt_parts.append("GitHub Issue Summary:")
    prompt_parts.append(issue_summary)

    prompt_parts.append("")
    prompt_parts.append("Repair Plan:")
    prompt_parts.append(repair_plan)

    prompt_parts.append("")
    prompt_parts.append("Relevant Files:")

    for file_path, score in relevant_files:
        prompt_parts.append("")
        prompt_parts.append(f"File: {file_path}")
        prompt_parts.append(f"Relevance score: {score}")

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read()

            prompt_parts.append("File content:")
            prompt_parts.append("```python")
            prompt_parts.append(content[:8000])
            prompt_parts.append("```")

        except Exception as error:
            prompt_parts.append(f"Could not read file: {error}")

    prompt_parts.append("")
    prompt_parts.append("Instructions:")
    prompt_parts.append("- Generate a unified diff patch only.")
    prompt_parts.append("- Do not rewrite the whole repository.")
    prompt_parts.append("- Modify only files that are necessary.")
    prompt_parts.append("- Add or update pytest tests if needed.")
    prompt_parts.append("- Return only the patch text.")
    prompt_parts.append("")
    prompt_parts.append("Expected patch format:")
    prompt_parts.append("--- a/path/to/file.py")
    prompt_parts.append("+++ b/path/to/file.py")
    prompt_parts.append("@@")
    prompt_parts.append("- old code")
    prompt_parts.append("+ new code")

    return "\n".join(prompt_parts)