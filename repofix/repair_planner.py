import logging
def create_repair_plan(issue_summary, relevant_files):
    plan = []

    plan.append("1. Read the GitHub issue and understand the reported bug.")
    plan.append("2. Inspect the most relevant Python files.")
    plan.append("3. Identify the function or class likely causing the bug.")
    plan.append("4. Modify the code to fix the incorrect behavior.")
    plan.append("5. Add or update a pytest regression test for the bug.")
    plan.append("6. Run pytest to check that the fix works.")
    plan.append("7. If tests fail, inspect the error and retry the fix.")

    if relevant_files:
        plan.append("")
        plan.append("Files to inspect first:")

        for file, score in relevant_files:
            plan.append(f"- {file} (score: {score})")

    return "\n".join(plan)