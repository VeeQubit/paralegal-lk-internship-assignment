"""Extract bench judges from Sri Lankan court judgments."""

import re
from typing import List


JUDGE_TITLE_PATTERN = re.compile(
    r"(?<![A-Za-z])(?:Chief\s+Justice|C\.?\s*J\.?|J)"
    r"\.?(?![A-Za-z])",
    re.IGNORECASE
)

BENCH_KEYWORD_PATTERN = re.compile(
    r"^\s*(Before|Present|Coram)\s*:?\s*(.*)$",
    re.IGNORECASE
)


def _extract_judges_from_line(line: str) -> List[str]:
    """Extract judge names from a line containing judicial titles."""

    judges = []
    matches = list(JUDGE_TITLE_PATTERN.finditer(line))
    previous_end = 0

    for match in matches:
        name = line[previous_end:match.start()]
        previous_end = match.end()

        name = re.sub(r"^\s*AND\s+", "", name, flags=re.IGNORECASE)
        name = re.sub(r"(?:,\s*PC)+\s*$", "", name, flags=re.IGNORECASE)
        name = name.strip(" \t.,:;-")

        if (
            2 < len(name) <= 60
            and re.search(r"[A-Za-z]", name)
        ):
            judges.append(name)

    return judges


def extract_bench_judges(text: str) -> List[str]:
    """Extract all judges listed as part of the court bench."""

    lines = text.splitlines()
    bench_judges = []

    for index, line in enumerate(lines):

        keyword = BENCH_KEYWORD_PATTERN.match(line)

        if not keyword:
            continue

        keyword_name = keyword.group(1).lower()
        same_line_text = keyword.group(2)

        if keyword_name == "before":

            # Judges may appear on the same line as Before.
            bench_judges.extend(
                _extract_judges_from_line(same_line_text)
            )

            # Check following lines for additional judges.
            for current_line in lines[index + 1:index + 15]:

                if re.match(
                    r"^\s*(?:Counsel|Councel|Appearances)\b",
                    current_line,
                    re.IGNORECASE
                ):
                    break

                if current_line.strip():
                    bench_judges.extend(
                        _extract_judges_from_line(current_line)
                    )

        elif keyword_name in ("present", "coram"):

            # In some judgments, names appear before Present/Coram.
            for current_line in lines[max(0, index - 6):index]:

                bench_judges.extend(
                    _extract_judges_from_line(current_line)
                )

            bench_judges.extend(
                _extract_judges_from_line(same_line_text)
            )

    # Fallback for judgments with judges listed directly
    # below the court heading.
    if not bench_judges:

        for line in lines[:30]:
            bench_judges.extend(
                _extract_judges_from_line(line)
            )

    # Remove duplicates while preserving original order.
    unique_judges = []
    seen = set()

    for judge in bench_judges:

        normalized = re.sub(
            r"[^a-z0-9]",
            "",
            judge.lower()
        )

        if normalized and normalized not in seen:
            seen.add(normalized)
            unique_judges.append(judge)

    return unique_judges
