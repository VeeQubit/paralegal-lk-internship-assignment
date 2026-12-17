"""Extract bench judges from Sri Lankan court judgments."""

import re
from typing import List


JUDGE_TITLE_PATTERN = re.compile(
    r"(?<=[,.])\s*(?:Chief\s+Justice|C\.?\s*J\.?|J)"
    r"\.?(?=\s|[,:.]|$)",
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



def _extract_signature_judges(text: str) -> List[str]:
    """Extract judge names from the final judgment signature section."""

    lines = text.splitlines()
    signature_judges = []

    designation_pattern = re.compile(
        r"\b(?:Chief\s+Justice|Judge\s+of\s+(?:the\s+)?"
        r"Supreme\s+Court)\b",
        re.IGNORECASE
    )

    # Judge names should be immediately before their designations.
    for index, line in enumerate(lines):

        if not designation_pattern.search(line):
            continue

        # Skip blank lines, but do not skip over another non-empty line.
        previous_index = index - 1

        while previous_index >= 0 and not lines[previous_index].strip():
            previous_index -= 1

        if previous_index < 0:
            continue

        candidate = lines[previous_index].strip()

        # Remove OCR punctuation surrounding the name.
        candidate = re.sub(r"^[\s.:;]+", "", candidate)
        candidate = re.sub(r"[\s.:;,]+$", "", candidate)

        # Ignore party labels and other non-judge headings.
        if candidate.lower() in {
            "petitioner",
            "respondent",
            "appellant",
            "applicant",
            "plaintiff",
            "defendant",
        }:
            continue

        # Reject agreement statements and ordinary text.
        if re.search(
            r"\b(?:I\s+agree|I\s+concur)\b",
            candidate,
            re.IGNORECASE
        ):
            continue

        # Judge names should be short and name-like.
        if not 2 < len(candidate) <= 60:
            continue

        words = candidate.replace(",", " ").split()

        if not 1 <= len(words) <= 6:
            continue

        if not re.fullmatch(
            r"[A-Za-z][A-Za-z.'-]*(?:\s+[A-Za-z][A-Za-z.'-]*)*"
            r"(?:,\s*PC)?",
            candidate
        ):
            continue

        signature_judges.append(candidate)

    # Remove duplicates while preserving order.
    unique_judges = []
    seen = set()

    for judge in signature_judges:
        normalized = re.sub(r"[^a-z0-9]", "", judge.lower())

        if normalized and normalized not in seen:
            seen.add(normalized)
            unique_judges.append(judge)

    return unique_judges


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

    # Prefer final signature names when the signature section
    # identifies the same number of judges as the bench.
    signature_judges = _extract_signature_judges(text)

    if (
        signature_judges
        and len(signature_judges) == len(unique_judges)
    ):
        return signature_judges

    return unique_judges


def _normalize_judge_name(name: str) -> str:
    """Normalize judge names for comparison."""

    if not name:
        return ""

    name = re.sub(
        r",?\s*(?:J\.?|CJ|Chief Justice|PC|C\.J\.)\s*$",
        "",
        name,
        flags=re.IGNORECASE
    )

    name = re.sub(r"[\'\":.,;]+", "", name)
    name = re.sub(r"\s+", " ", name.strip())

    return name.lower()


def _extract_judge_surname(name: str) -> str:
    """Extract the surname for flexible judge-name matching."""

    normalized = _normalize_judge_name(name)
    words = normalized.split()

    return words[-1] if words else ""


def _find_agreeing_judges(text: str) -> set:
    """Find judges who have written agreement statements."""

    agreeing = set()
    lines = text.splitlines()

    # Agreement statements usually appear near the end.
    recent_lines = lines[-50:]

    for index, line in enumerate(recent_lines):

        if not re.search(
            r"\b(?:I|1)\s+(?:agree|concur)\b",
            line,
            re.IGNORECASE
        ):
            continue

        # Check whether the judge name is on the same line.
        match = re.match(
            r"^\s*(.+?)\s*,?\s*"
            r"(?:J\.?|CJ|Chief Justice|PC|C\.J\.)?"
            r"\s*[-–:]*\s*(?:I|1)\s+(?:agree|concur)",
            line,
            re.IGNORECASE
        )

        if match:
            judge_name = match.group(1).strip()
            normalized = _normalize_judge_name(judge_name)

            if normalized:
                agreeing.add(normalized)

        # Otherwise, check the previous line for the judge name.
        elif index > 0:

            previous_line = recent_lines[index - 1].strip()

            previous_line = re.sub(
                r",?\s*(?:J\.?|CJ|Chief Justice|PC|C\.J\.)\s*$",
                "",
                previous_line,
                flags=re.IGNORECASE
            )

            normalized = _normalize_judge_name(previous_line)

            if normalized:
                agreeing.add(normalized)

    return agreeing


def _judge_agrees(
    judge_name: str,
    agreeing_judges: set
) -> bool:
    """Check whether a bench judge appears in the agreement list."""

    normalized = _normalize_judge_name(judge_name)

    if normalized in agreeing_judges:
        return True

    surname = _extract_judge_surname(judge_name)

    return any(
        _extract_judge_surname(agreeing) == surname
        for agreeing in agreeing_judges
        if surname
    )


def extract_author_judges(text: str) -> List[str]:
    """Extract the judge or judges who authored the judgment."""

    bench = extract_bench_judges(text)
    agreeing_judges = _find_agreeing_judges(text)

    if not agreeing_judges:
        return bench[:1]

    author_judges = [
        judge
        for judge in bench
        if not _judge_agrees(judge, agreeing_judges)
    ]

    return author_judges if author_judges else bench[:1]
