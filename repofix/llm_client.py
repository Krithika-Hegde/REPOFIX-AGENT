import os
import logging

from dotenv import load_dotenv

# Set up logging
logger = logging.getLogger(__name__)


DEFAULT_OPENAI_MODEL = "gpt-4o"
DEFAULT_HF_MODEL = "deepseek-ai/deepseek-coder-1.3b-base"
USE_MOCK_LLM = True


_hf_model_cache = {}


def _is_unified_diff(patch_text):
    lines = patch_text.splitlines()

    has_old_file = any(line.startswith("--- ") for line in lines)
    has_new_file = any(line.startswith("+++ ") for line in lines)
    has_hunk = any(line.startswith("@@") for line in lines)

    return has_old_file and has_new_file and has_hunk


def _validate_patch_text(patch_text, repo_path=None):
    # Strip leading/trailing blank lines but preserve final newline that git needs
    patch_text = '\n'.join(line for line in patch_text.split('\n') if line.strip())
    patch_text += '\n'

    if not patch_text:
        raise ValueError("The LLM returned an empty response.")

    if patch_text.startswith("```") or patch_text.endswith("```"):
        raise ValueError(
            "The LLM returned Markdown formatting instead of raw unified diff text."
        )

    first_line = next(
        (line for line in patch_text.splitlines() if line.strip()),
        "",
    )

    if not first_line.startswith(("diff --git ", "--- ", "Index: ")):
        raise ValueError("The LLM response did not start with raw patch text.")

    if not _is_unified_diff(patch_text):
        raise ValueError("The LLM response was not a valid unified diff.")

    if repo_path:
        _validate_patch_paths(patch_text, repo_path)

    return patch_text


def _validate_patch_paths(patch_text, repo_path):
    repo_path = os.path.abspath(repo_path)

    for line in patch_text.splitlines():
        if line.startswith("--- ") or line.startswith("+++ "):
            file_path = line[4:].split("\t")[0]
            if file_path.startswith("a/"):
                file_path = file_path[2:]
            elif file_path.startswith("b/"):
                file_path = file_path[2:]

            # Skip validation for /dev/null (used for new files in patches)
            if file_path == "/dev/null":
                continue

            full_path = os.path.abspath(os.path.join(repo_path, file_path))
            if not full_path.startswith(repo_path + os.sep) and full_path != repo_path:
                raise ValueError(
                    f"Patch attempts to modify file outside repository: {file_path}"
                )


def generate_patch_with_mock_llm(patch_prompt, model=None, repo_path=None):
    if not patch_prompt or not patch_prompt.strip():
        raise ValueError("Patch prompt is empty.")

    mock_patch = (
        "--- a/repofix/repair_planner.py\n"
        "+++ b/repofix/repair_planner.py\n"
        "@@ -1,2 +1,3 @@\n"
        "+import logging\n"
        " def create_repair_plan(issue_summary, relevant_files):\n"
        "     plan = []\n"
    )

    return _validate_patch_text(mock_patch, repo_path=repo_path)


def generate_patch_with_huggingface(patch_prompt, model=None, repo_path=None):
    if not patch_prompt or not patch_prompt.strip():
        raise ValueError("Patch prompt is empty.")

    model_id = model or DEFAULT_HF_MODEL

    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as error:
        raise RuntimeError(
            "The transformers package is not installed. Run: pip install -r requirements.txt"
        ) from error

    try:
        if model_id not in _hf_model_cache:
            tokenizer = AutoTokenizer.from_pretrained(model_id)
            model_obj = AutoModelForCausalLM.from_pretrained(model_id)
            _hf_model_cache[model_id] = (tokenizer, model_obj)
        else:
            tokenizer, model_obj = _hf_model_cache[model_id]
    except Exception as error:
        raise RuntimeError(
            f"Failed to load HuggingFace model '{model_id}': {error}\n"
            "Make sure the model ID is correct and you have internet access."
        ) from error

    system_message = (
        "Generate a unified diff patch for the following bug-fix task.\n"
        "Return ONLY the raw unified diff text.\n"
        "Do not include markdown code fences or explanations.\n"
        "Start directly with 'diff --git' or '---' line."
    )

    full_prompt = f"{system_message}\n\n{patch_prompt}"

    try:
        inputs = tokenizer.encode(full_prompt, return_tensors="pt")
        outputs = model_obj.generate(
            inputs,
            max_length=2000,
            temperature=0.7,
            top_p=0.95,
            do_sample=True,
        )
        patch_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    except Exception as error:
        raise RuntimeError(f"HuggingFace generation failed: {error}") from error

    patch_text = patch_text.strip()

    if "```" in patch_text:
        start_fence = patch_text.find("```")
        if start_fence != -1:
            start_content = patch_text.find("\n", start_fence)
            if start_content != -1:
                start_content += 1
                end_fence = patch_text.find("```", start_content)
                if end_fence != -1:
                    patch_text = patch_text[start_content:end_fence].strip()

    return _validate_patch_text(patch_text, repo_path=repo_path)


def generate_patch_with_llm(patch_prompt, model=None, repo_path=None, use_openai=False):
    msg = f"generate_patch_with_llm called - USE_MOCK_LLM={USE_MOCK_LLM}"
    logger.info(msg)
    print(f"INFO: {msg}")

    logger.debug(f"Prompt length: {len(patch_prompt) if patch_prompt else 0} chars")
    print(f"DEBUG: Prompt length: {len(patch_prompt) if patch_prompt else 0} chars")

    if not patch_prompt or not patch_prompt.strip():
        error_msg = "Patch prompt is empty"
        logger.error(error_msg)
        print(f"ERROR: {error_msg}")
        raise ValueError(error_msg)

    load_dotenv()

    if USE_MOCK_LLM:
        msg = "Using mock LLM for patch generation"
        logger.info(msg)
        print(f"INFO: {msg}")

        result = generate_patch_with_mock_llm(patch_prompt, model=model, repo_path=repo_path)
        msg = f"Mock patch generated - length: {len(result) if result else 0} chars"
        logger.info(msg)
        print(f"INFO: {msg}")
        return result

    if use_openai:
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set. Add it to your .env file.")

        model_name = model or os.getenv("OPENAI_MODEL", DEFAULT_OPENAI_MODEL)

        try:
            from openai import OpenAI, OpenAIError
        except ImportError as error:
            raise RuntimeError(
                "The openai package is not installed. Run: pip install -r requirements.txt"
            ) from error

        client = OpenAI(api_key=api_key)

        system_message = (
            "Generate a unified diff patch for the following bug-fix task.\n"
            "Return only raw unified diff text. Do not include Markdown fences, "
            "explanations, or commentary."
        )

        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": patch_prompt},
                ],
            )
        except OpenAIError as error:
            raise RuntimeError(f"OpenAI API request failed: {error}") from error

        patch_text = response.choices[0].message.content
        return _validate_patch_text(patch_text, repo_path=repo_path)

    return generate_patch_with_huggingface(patch_prompt, model=model, repo_path=repo_path)
