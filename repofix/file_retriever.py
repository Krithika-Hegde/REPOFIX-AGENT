from sentence_transformers import SentenceTransformer


_model = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def _read_file_safely(file_path, max_chars=10000):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read(max_chars)
        return content
    except Exception:
        return ""


def find_relevant_files(issue, python_files):
    issue_text = f"{issue['title']} {issue['body']}"

    if not issue_text.strip() or not python_files:
        return []

    model = _get_model()

    issue_embedding = model.encode(issue_text, convert_to_tensor=True)

    scored_files = []

    for file_path in python_files:
        file_content = _read_file_safely(file_path)

        if not file_content.strip():
            continue

        file_embedding = model.encode(file_content, convert_to_tensor=True)

        similarity = float((issue_embedding @ file_embedding).item() /
                          (issue_embedding.norm() * file_embedding.norm()).item())

        if similarity > 0.1:
            scored_files.append((file_path, similarity))

    scored_files.sort(key=lambda item: item[1], reverse=True)

    return scored_files[:5]