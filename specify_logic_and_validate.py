"""VLSI Task 1 - Specify Logic: Dataset analysis, truth table generation, and validation.

Self-contained script for `SWYNEX_FINAL_SUBMISSION`. Reads the unmodified
practice dataset (`inputs/practice-data.csv`) and synthetic validation cases
(`inputs/synthetic_validation_cases.csv`), derives the Boolean logic equation
directly from the 16 practice records, generates `outputs/truth_table.csv` and
`outputs/validation_results.csv`, and writes an execution log to
`evidence/validation_log.txt`.
"""

from __future__ import annotations

import csv
import datetime
import hashlib
import platform
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
INPUTS_DIR = ROOT_DIR / "inputs"
REFERENCE_DIR = ROOT_DIR / "reference"
PRACTICE_CSV = INPUTS_DIR / "practice-data.csv"
DATA_DICT_CSV = INPUTS_DIR / "data-dictionary.csv"
SYNTHETIC_CASES_CSV = INPUTS_DIR / "synthetic_validation_cases.csv"
VALIDATION_TEMPLATE_CSV = ROOT_DIR / "validation-template.csv"
TRUTH_TABLE_OUT = ROOT_DIR / "outputs" / "truth_table.csv"
VALIDATION_RESULTS_OUT = ROOT_DIR / "outputs" / "validation_results.csv"
EVIDENCE_LOG_OUT = ROOT_DIR / "evidence" / "validation_log.txt"

INPUT_SIGNAL_FIELDS = ("reset", "enable", "input_a", "input_b")
EXPECTED_PRACTICE_FIELDS = (
    "case_id",
    "reset",
    "enable",
    "input_a",
    "input_b",
    "expected_output",
)
EXPECTED_TEMPLATE_FIELDS = [
    "test_id",
    "test_case",
    "expected",
    "observed",
    "pass_fail",
    "evidence",
]
VALID_BINARY_VALUES = {"0", "1"}


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest for integrity verification."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_binary_fields(row: dict[str, str], fields: tuple[str, ...]) -> tuple[str | None, dict[str, int] | None]:
    """Validate required binary fields without silently replacing missing or invalid values."""
    missing: list[str] = []
    invalid: list[tuple[str, str]] = []
    parsed: dict[str, int] = {}

    for field in fields:
        raw_val = row.get(field)
        if raw_val is None or raw_val.strip() == "":
            missing.append(field)
        else:
            stripped = raw_val.strip()
            if stripped not in VALID_BINARY_VALUES:
                invalid.append((field, raw_val))
            else:
                parsed[field] = int(stripped)

    if missing:
        return f"ERROR:MISSING_INPUT ({', '.join(missing)})", None
    if invalid:
        details = ", ".join(f"{name}={val!r}" for name, val in invalid)
        return f"ERROR:INVALID_BINARY ({details})", None
    return None, parsed


def derive_sop_minterms(records: list[dict[str, str]]) -> tuple[list[int], str]:
    """Derive canonical Sum-of-Products minterms and expression from dataset rows."""
    seen_vectors: set[tuple[int, int, int, int]] = set()
    active_minterms: list[int] = []
    active_terms_text: list[str] = []

    for row in records:
        err, parsed = validate_binary_fields(row, INPUT_SIGNAL_FIELDS + ("expected_output",))
        if err or parsed is None:
            raise ValueError(f"Practice dataset row {row.get('case_id')} failed validation: {err}")

        vector = (
            parsed["reset"],
            parsed["enable"],
            parsed["input_a"],
            parsed["input_b"],
        )
        if vector in seen_vectors:
            raise ValueError(f"Duplicate input vector {vector} in practice dataset.")
        seen_vectors.add(vector)

        minterm_idx = (vector[0] << 3) | (vector[1] << 2) | (vector[2] << 1) | vector[3]
        if parsed["expected_output"] == 1:
            active_minterms.append(minterm_idx)
            literals = [
                field if bit == 1 else f"~{field}"
                for field, bit in zip(INPUT_SIGNAL_FIELDS, vector)
            ]
            active_terms_text.append(" & ".join(literals))

    if len(seen_vectors) != 16:
        raise ValueError(f"Expected 16 unique 4-bit vectors, found {len(seen_vectors)}.")

    equation = " | ".join(active_terms_text) if active_terms_text else "0"
    return sorted(active_minterms), f"output = {equation}"


def evaluate_derived_logic(active_minterms: set[int], reset: int, enable: int, input_a: int, input_b: int) -> int:
    """Evaluate output strictly from the dataset-derived minterm set."""
    minterm_idx = (reset << 3) | (enable << 2) | (input_a << 1) | input_b
    return 1 if minterm_idx in active_minterms else 0


def describe_functional_state(reset: int, enable: int, input_a: int, input_b: int) -> str:
    """Return a concise hardware behavior description for a truth-table row."""
    if reset == 1:
        return "Reset asserted (reset=1 forces output=0)"
    if enable == 0:
        return "Controller disabled (enable=0 gates output=0)"
    if input_a == 1 and input_b == 1:
        return "Enabled AND active (input_a=1 & input_b=1 -> output=1)"
    return "Enabled AND inactive (output=0)"


def load_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Load CSV header and rows preserving all values as strings."""
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fieldnames = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    return fieldnames, rows


def generate_truth_table(
    practice_rows: list[dict[str, str]],
    active_minterms: set[int],
) -> tuple[list[dict[str, str]], int]:
    """Generate outputs/truth_table.csv rows and count exact matches against expected_output."""
    output_rows: list[dict[str, str]] = []
    match_count = 0

    for row in practice_rows:
        _, parsed = validate_binary_fields(row, INPUT_SIGNAL_FIELDS + ("expected_output",))
        assert parsed is not None
        r, e, a, b = parsed["reset"], parsed["enable"], parsed["input_a"], parsed["input_b"]
        expected = parsed["expected_output"]
        derived = evaluate_derived_logic(active_minterms, r, e, a, b)
        is_match = expected == derived
        if is_match:
            match_count += 1

        minterm_idx = (r << 3) | (e << 2) | (a << 1) | b
        output_rows.append(
            {
                "minterm": f"m{minterm_idx}",
                "case_id": row["case_id"],
                "reset": str(r),
                "enable": str(e),
                "input_a": str(a),
                "input_b": str(b),
                "expected_output": str(expected),
                "derived_output": str(derived),
                "match": "YES" if is_match else "NO",
                "functional_state": describe_functional_state(r, e, a, b),
            }
        )

    TRUTH_TABLE_OUT.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "minterm",
        "case_id",
        "reset",
        "enable",
        "input_a",
        "input_b",
        "expected_output",
        "derived_output",
        "match",
        "functional_state",
    ]
    with TRUTH_TABLE_OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)

    return output_rows, match_count


def run_validation_cases(
    synthetic_rows: list[dict[str, str]],
    practice_rows: list[dict[str, str]],
    active_minterms: set[int],
    truth_match_count: int,
) -> tuple[list[dict[str, str]], bool]:
    """Execute validation on synthetic test cases and the full 16-record practice dataset."""
    results: list[dict[str, str]] = []
    all_passed = True

    for row in synthetic_rows:
        test_id = row["test_id"]
        case_id = row["case_id"]
        category = row["test_category"]
        is_synthetic = row["is_synthetic"].strip().lower() == "true"
        expected_raw = row["expected_result"].strip()
        synthetic_tag = "[SYNTHETIC]" if is_synthetic else "[PRACTICE]"

        input_snapshot = (
            f"reset={row['reset']!r}, enable={row['enable']!r}, "
            f"input_a={row['input_a']!r}, input_b={row['input_b']!r}"
        )

        err, parsed = validate_binary_fields(row, INPUT_SIGNAL_FIELDS)
        if err is not None:
            observed_short = err.split(" ", 1)[0]
            observed_detail = f"{err} [inputs: {input_snapshot}]"
        else:
            assert parsed is not None
            out_bit = evaluate_derived_logic(
                active_minterms,
                parsed["reset"],
                parsed["enable"],
                parsed["input_a"],
                parsed["input_b"],
            )
            observed_short = str(out_bit)
            observed_detail = f"{out_bit} [inputs: {input_snapshot}]"

        passed = observed_short == expected_raw
        if not passed:
            all_passed = False

        results.append(
            {
                "test_id": test_id,
                "test_case": f"{synthetic_tag} {category} ({case_id})",
                "expected": expected_raw,
                "observed": observed_detail,
                "pass_fail": "PASS" if passed else "FAIL",
                "evidence": "inputs/synthetic_validation_cases.csv; evidence/validation_log.txt",
            }
        )

    # Full 16-row regression check against inputs/practice-data.csv
    total_practice = len(practice_rows)
    practice_passed = truth_match_count == total_practice
    if not practice_passed:
        all_passed = False

    results.append(
        {
            "test_id": "T07",
            "test_case": "Full 16-record practice dataset verification (T01-T16)",
            "expected": f"{total_practice}/{total_practice} exact matches",
            "observed": f"{truth_match_count}/{total_practice} exact matches",
            "pass_fail": "PASS" if practice_passed else "FAIL",
            "evidence": "inputs/practice-data.csv; outputs/truth_table.csv; evidence/validation_log.txt",
        }
    )

    VALIDATION_RESULTS_OUT.parent.mkdir(parents=True, exist_ok=True)
    with VALIDATION_RESULTS_OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=EXPECTED_TEMPLATE_FIELDS)
        writer.writeheader()
        writer.writerows(results)

    return results, all_passed


def main() -> int:
    """Run complete logic derivation, truth table generation, and validation workflow."""
    log_lines: list[str] = []

    def log(msg: str = "") -> None:
        print(msg)
        log_lines.append(msg)

    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    log("=== SWYNEX VLSI Task 1 - Specify Logic: Python Verification Log ===")
    log(f"Timestamp (UTC): {timestamp}")
    log(f"Python Version : {platform.python_version()}")
    log(f"Platform       : {platform.platform()}")
    log("")

    # 1. Verify original supplied files separately from synthetic working files
    log("--- Original Supplied File Integrity (SHA-256) ---")
    for file_path in (
        DATA_DICT_CSV,
        PRACTICE_CSV,
        VALIDATION_TEMPLATE_CSV,
        REFERENCE_DIR / "learning-guide.pdf",
        REFERENCE_DIR / "task-brief.pdf",
        REFERENCE_DIR / "submission-checklist.pdf",
    ):
        log(f"  {str(file_path.relative_to(ROOT_DIR)):38s} : {sha256_file(file_path)}")
    log("")

    log("--- Synthetic Input File Integrity (SHA-256) ---")
    log(f"  {str(SYNTHETIC_CASES_CSV.relative_to(ROOT_DIR)):38s} : {sha256_file(SYNTHETIC_CASES_CSV)}")
    log("")

    # Verify original validation-template.csv retains exact six columns
    template_headers, _ = load_csv_rows(VALIDATION_TEMPLATE_CSV)
    if template_headers != EXPECTED_TEMPLATE_FIELDS:
        raise ValueError(
            f"Unexpected headers in {VALIDATION_TEMPLATE_CSV.name}: {template_headers} != {EXPECTED_TEMPLATE_FIELDS}"
        )

    # 2. Load and check inputs/practice-data.csv
    practice_headers, practice_rows = load_csv_rows(PRACTICE_CSV)
    if tuple(practice_headers) != EXPECTED_PRACTICE_FIELDS:
        raise ValueError(
            f"Unexpected headers in practice-data.csv: {practice_headers} != {EXPECTED_PRACTICE_FIELDS}"
        )
    log(f"Loaded {len(practice_rows)} records from {PRACTICE_CSV.relative_to(ROOT_DIR)} with fields {practice_headers}.")

    # 3. Derive logic equation directly from dataset
    minterms, equation = derive_sop_minterms(practice_rows)
    active_minterms = set(minterms)
    log(f"Active minterms (expected_output == 1): {['m' + str(m) for m in minterms]}")
    log(f"Derived logic equation                 : {equation}")
    log("")

    # 4. Generate truth table
    truth_rows, match_count = generate_truth_table(practice_rows, active_minterms)
    log(f"Generated {TRUTH_TABLE_OUT.relative_to(ROOT_DIR)} ({len(truth_rows)} rows, {match_count}/16 matches).")
    log("")

    # 5. Run synthetic & full dataset validation
    _, synthetic_rows = load_csv_rows(SYNTHETIC_CASES_CSV)
    validation_rows, all_passed = run_validation_cases(
        synthetic_rows, practice_rows, active_minterms, match_count
    )
    log(f"Generated {VALIDATION_RESULTS_OUT.relative_to(ROOT_DIR)} ({len(validation_rows)} validation cases):")
    for res in validation_rows:
        log(
            f"  [{res['pass_fail']}] {res['test_id']} | {res['test_case']} | "
            f"expected={res['expected']} | observed={res['observed']}"
        )
    log("")
    log(f"Overall Validation Status: {'ALL PASSED' if all_passed else 'FAILED'}")

    EVIDENCE_LOG_OUT.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE_LOG_OUT.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
