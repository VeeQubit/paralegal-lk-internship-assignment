"""Handle JSON output generation."""

import json
from pathlib import Path
from typing import List


def save_judgment_result(
    source_file: str,
    bench: List[str],
    author_judge: List[str],
    output_dir: str = "output"
) -> Path:
    """Save extracted judgment information as a JSON file."""

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    result = {
        "source_file": source_file,
        "bench": bench,
        "author_judge": author_judge
    }

    json_path = output_path / f"{Path(source_file).stem}.json"

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    return json_path
