# SWYNEX VLSI Design Internship — Task 1: Specify Logic

## 1. Project Objective

This submission specifies and validates the digital logic behavior for a simulated digital controller using the supplied fictional practice dataset ([`inputs/practice-data.csv`](inputs/practice-data.csv)) and field specification ([`inputs/data-dictionary.csv`](inputs/data-dictionary.csv)), following [`reference/task-brief.pdf`](reference/task-brief.pdf), [`reference/learning-guide.pdf`](reference/learning-guide.pdf), and [`reference/submission-checklist.pdf`](reference/submission-checklist.pdf).

Deliverables inside this submission folder:
1. Preserved original input, template, and reference documents ([`inputs/practice-data.csv`](inputs/practice-data.csv), [`inputs/data-dictionary.csv`](inputs/data-dictionary.csv), [`validation-template.csv`](validation-template.csv), and [`reference/`](reference/)).
2. Exact Boolean logic equation derived strictly from the 16 practice records without inventing rules.
3. Complete 16-row truth table ([`outputs/truth_table.csv`](outputs/truth_table.csv)).
4. Clock and reset assumptions documented clearly below.
5. Automated Python validation script ([`src/specify_logic_and_validate.py`](src/specify_logic_and_validate.py)) and complete 7-case validation report ([`outputs/validation_results.csv`](outputs/validation_results.csv)) with captured execution evidence ([`evidence/validation_log.txt`](evidence/validation_log.txt)).

---

## 2. Dataset Description

Per [`inputs/data-dictionary.csv`](inputs/data-dictionary.csv) and [`inputs/practice-data.csv`](inputs/practice-data.csv), the supplied dataset contains **16 fictional practice records** (`T01`–`T16`) across **6 fields**:

| # | Field Name | Example | Meaning / Role | Value Type & Units | Domain Constraint |
|---|---|---|---|---|---|
| 1 | `case_id` | `T01` | Synthetic test vector identifier | Text string | Preserve as text; non-logical identifier |
| 2 | `reset` | `0` | Reset control signal | Binary bit (`0` or `1`, dimensionless, fictional) | Strict `{'0', '1'}` (active-high) |
| 3 | `enable` | `0` | Enable control signal | Binary bit (`0` or `1`, dimensionless, fictional) | Strict `{'0', '1'}` (active-high) |
| 4 | `input_a` | `0` | First binary data input | Binary bit (`0` or `1`, dimensionless, fictional) | Strict `{'0', '1'}` |
| 5 | `input_b` | `0` | Second binary data input | Binary bit (`0` or `1`, dimensionless, fictional) | Strict `{'0', '1'}` |
| 6 | `expected_output` | `0` | Reference controller output | Binary bit (`0` or `1`, dimensionless, fictional) | Strict `{'0', '1'}` |

- **Complete Input Space Coverage:** Four binary inputs (`reset`, `enable`, `input_a`, `input_b`) span all $2^4 = 16$ possible combinations (`0000` through `1111`), leaving zero undefined combinations or don't-cares.
- **No Silent Replacement:** Empty or non-binary fields are never coerced to `0` or `1`; they are explicitly rejected and logged as validation errors.

---

## 3. Boolean Logic Equation

Inspecting all 16 rows in [`inputs/practice-data.csv`](inputs/practice-data.csv):
- **Rows `T09`–`T16` (`reset = 1`):** `expected_output = 0` for all 8 combinations of `(enable, input_a, input_b)`, including `T16` (`1, 1, 1, 1 -> 0`).
- **Rows `T01`–`T04` (`reset = 0, enable = 0`):** `expected_output = 0` for all 4 combinations of `(input_a, input_b)`.
- **Rows `T05`–`T08` (`reset = 0, enable = 1`):** Only `T08` (`input_a = 1, input_b = 1`) produces `expected_output = 1`; `T05` (`0, 0`), `T06` (`0, 1`), and `T07` (`1, 0`) produce `0`.

Extracting active Sum-of-Products (SOP) minterms programmatically in [`src/specify_logic_and_validate.py`](src/specify_logic_and_validate.py) yields a single active minterm, **`m7`** (`0111`), giving the exact minimal Boolean equation:

$$\text{output} = \overline{\text{reset}} \cdot \text{enable} \cdot \text{input\_a} \cdot \text{input\_b}$$

In Python bitwise notation (as derived in the script):

```text
output = ~reset & enable & input_a & input_b
```

---

## 4. Complete Truth Table

Generated programmatically in [`outputs/truth_table.csv`](outputs/truth_table.csv), matching all `16/16` records of [`inputs/practice-data.csv`](inputs/practice-data.csv):

| Minterm | `case_id` | `reset` | `enable` | `input_a` | `input_b` | `expected_output` | `derived_output` | Match | Functional State |
|---|---|---|---|---|---|---|---|---|---|
| `m0` | `T01` | 0 | 0 | 0 | 0 | 0 | 0 | YES | Controller disabled (`enable=0` gates output `0`) |
| `m1` | `T02` | 0 | 0 | 0 | 1 | 0 | 0 | YES | Controller disabled (`enable=0` gates output `0`) |
| `m2` | `T03` | 0 | 0 | 1 | 0 | 0 | 0 | YES | Controller disabled (`enable=0` gates output `0`) |
| `m3` | `T04` | 0 | 0 | 1 | 1 | 0 | 0 | YES | Controller disabled (`enable=0` gates output `0`) |
| `m4` | `T05` | 0 | 1 | 0 | 0 | 0 | 0 | YES | Enabled AND inactive (`output=0`) |
| `m5` | `T06` | 0 | 1 | 0 | 1 | 0 | 0 | YES | Enabled AND inactive (`output=0`) |
| `m6` | `T07` | 0 | 1 | 1 | 0 | 0 | 0 | YES | Enabled AND inactive (`output=0`) |
| `m7` | `T08` | 0 | 1 | 1 | 1 | 1 | 1 | YES | Enabled AND active (`input_a=1 & input_b=1 -> output=1`) |
| `m8` | `T09` | 1 | 0 | 0 | 0 | 0 | 0 | YES | Reset asserted (`reset=1` forces output `0`) |
| `m9` | `T10` | 1 | 0 | 0 | 1 | 0 | 0 | YES | Reset asserted (`reset=1` forces output `0`) |
| `m10` | `T11` | 1 | 0 | 1 | 0 | 0 | 0 | YES | Reset asserted (`reset=1` forces output `0`) |
| `m11` | `T12` | 1 | 0 | 1 | 1 | 0 | 0 | YES | Reset asserted (`reset=1` forces output `0`) |
| `m12` | `T13` | 1 | 1 | 0 | 0 | 0 | 0 | YES | Reset asserted (`reset=1` forces output `0`) |
| `m13` | `T14` | 1 | 1 | 0 | 1 | 0 | 0 | YES | Reset asserted (`reset=1` forces output `0`) |
| `m14` | `T15` | 1 | 1 | 1 | 0 | 0 | 0 | YES | Reset asserted (`reset=1` forces output `0`) |
| `m15` | `T16` | 1 | 1 | 1 | 1 | 0 | 0 | YES | Reset asserted (`reset=1` forces output `0`) |

**Priority Hierarchy:**
1. **`reset = 1` (`m8`–`m15`):** Active-high reset forces `output = 0` regardless of `enable`, `input_a`, or `input_b`.
2. **`reset = 0, enable = 0` (`m0`–`m3`):** Disabled controller gates `output = 0` regardless of `input_a` or `input_b`.
3. **`reset = 0, enable = 1` (`m4`–`m7`):** Output equals `input_a AND input_b`, evaluating to `1` only at `m7` (`T08`).

---

## 5. Clock and Reset Assumptions

1. **Clock Assumptions:**
   - Neither [`inputs/practice-data.csv`](inputs/practice-data.csv) nor [`inputs/data-dictionary.csv`](inputs/data-dictionary.csv) contains a `clock` (`clk`) signal or previous-state column.
   - At the dataset specification level, each row is evaluated independently as a **combinational** (zero-state, single-vector) logic function.
   - If realized in synchronous VLSI RTL, inputs (`reset`, `enable`, `input_a`, `input_b`) are assumed sampled on the rising edge of `clk` (`posedge clk`) meeting setup and hold timing constraints, with deterministic single-cycle behavior.
2. **Reset Assumptions:**
   - **Active-high (`reset = 1`):** Proven by rows `T09`–`T16`, where `reset = 1` forces `expected_output = 0` for all input combinations.
   - **Highest priority:** Overrides `enable = 1`, `input_a = 1`, and `input_b = 1` (compare `T08` vs. `T16`).
   - **Synchronous vs. Asynchronous:** Cannot be distinguished from static CSV rows alone. In combinational form, reset acts immediately; in clocked RTL, either synchronous active-high reset or asynchronous assert with synchronized deassertion satisfies all 16 truth-table rows.

---

## 6. Tools Used

- **Python:** Python `3.14.0` standard library only (`csv`, `datetime`, `hashlib`, `pathlib`, `platform`, `sys`) — no external dependencies or virtual environments required.
- **Operating Environment:** `Windows-11-10.0.26300-SP0` local workspace.
- **Validation Script:** [`src/specify_logic_and_validate.py`](src/specify_logic_and_validate.py).

---

## 7. Validation Methodology

[`src/specify_logic_and_validate.py`](src/specify_logic_and_validate.py) executes the following pipeline:
1. **Separate Integrity Verification:** Computes SHA-256 checksums for all 6 unmodified original supplied files separately from synthetic input files, and verifies [`validation-template.csv`](validation-template.csv) preserves its exact 6 columns (`test_id, test_case, expected, observed, pass_fail, evidence`).
2. **Data-Driven Equation Derivation:** Reads [`inputs/practice-data.csv`](inputs/practice-data.csv), checks all 6 headers and all 16 unique 4-bit vectors (`0000`–`1111`), and extracts active SOP minterms (`['m7']`) where `expected_output == 1`.
3. **Truth Table Generation & Verification:** Writes [`outputs/truth_table.csv`](outputs/truth_table.csv) and checks every row against `expected_output`.
4. **Strict Synthetic Input Validation:** Loads `[SYNTHETIC]` cases from [`inputs/synthetic_validation_cases.csv`](inputs/synthetic_validation_cases.csv) and runs `validate_binary_fields(...)`:
   - Missing/empty fields return `ERROR:MISSING_INPUT (<field>)` without silent replacement.
   - Non-binary values outside `{'0', '1'}` return `ERROR:INVALID_BINARY (<field>=<val>)`.
   - Valid binary inputs evaluate the derived minterm equation.
5. **Results & Evidence Output:** Writes all 7 validation cases (`T01`–`T07`) to [`outputs/validation_results.csv`](outputs/validation_results.csv) using the exact 6-column schema of [`validation-template.csv`](validation-template.csv) (keeping [`validation-template.csv`](validation-template.csv) untouched), and saves execution logs to [`evidence/validation_log.txt`](evidence/validation_log.txt).

---

## 8. Actual Test Results

Observed from running `python src/specify_logic_and_validate.py` inside `SWYNEX_FINAL_SUBMISSION` (exit code `0`, `Overall Validation Status: ALL PASSED`; UTC timestamp in [`evidence/validation_log.txt`](evidence/validation_log.txt)), recorded in [`outputs/validation_results.csv`](outputs/validation_results.csv):

| `test_id` | `test_case` | `expected` | `observed` | `pass_fail` | `evidence` |
|---|---|---|---|---|---|
| `T01` | `[SYNTHETIC] Normal input (SYN_01)` | `1` | `1 [inputs: reset='0', enable='1', input_a='1', input_b='1']` | `PASS` | `inputs/synthetic_validation_cases.csv; evidence/validation_log.txt` |
| `T02` | `[SYNTHETIC] Missing or empty input (SYN_02)` | `ERROR:MISSING_INPUT` | `ERROR:MISSING_INPUT (input_a) [inputs: reset='0', enable='1', input_a='', input_b='1']` | `PASS` | `inputs/synthetic_validation_cases.csv; evidence/validation_log.txt` |
| `T03` | `[SYNTHETIC] Constraint violation (SYN_03)` | `ERROR:INVALID_BINARY` | `ERROR:INVALID_BINARY (reset='2') [inputs: reset='2', enable='1', input_a='1', input_b='1']` | `PASS` | `inputs/synthetic_validation_cases.csv; evidence/validation_log.txt` |
| `T04` | `[SYNTHETIC] Normal input (reset override) (SYN_04)` | `0` | `0 [inputs: reset='1', enable='1', input_a='1', input_b='1']` | `PASS` | `inputs/synthetic_validation_cases.csv; evidence/validation_log.txt` |
| `T05` | `[SYNTHETIC] Normal input (disabled) (SYN_05)` | `0` | `0 [inputs: reset='0', enable='0', input_a='1', input_b='1']` | `PASS` | `inputs/synthetic_validation_cases.csv; evidence/validation_log.txt` |
| `T06` | `[SYNTHETIC] Constraint violation (non-numeric) (SYN_06)` | `ERROR:INVALID_BINARY` | `ERROR:INVALID_BINARY (input_a='X') [inputs: reset='0', enable='1', input_a='X', input_b='1']` | `PASS` | `inputs/synthetic_validation_cases.csv; evidence/validation_log.txt` |
| `T07` | `Full 16-record practice dataset verification (T01-T16)` | `16/16 exact matches` | `16/16 exact matches` | `PASS` | `inputs/practice-data.csv; outputs/truth_table.csv; evidence/validation_log.txt` |

---

## 9. Evidence References

- **Execution Log & SHA-256 Checksums:** [`evidence/validation_log.txt`](evidence/validation_log.txt) (genuine CLI output log; no screenshot image files are fabricated).
- **Generated Truth Table:** [`outputs/truth_table.csv`](outputs/truth_table.csv).
- **Validation Results (`T01`–`T07`):** [`outputs/validation_results.csv`](outputs/validation_results.csv).
- **Original Supplied Template (Unchanged):** [`validation-template.csv`](validation-template.csv).
- **Original & Synthetic Inputs:** [`inputs/practice-data.csv`](inputs/practice-data.csv), [`inputs/data-dictionary.csv`](inputs/data-dictionary.csv), [`inputs/synthetic_validation_cases.csv`](inputs/synthetic_validation_cases.csv).
- **Reference Documents:** [`reference/learning-guide.pdf`](reference/learning-guide.pdf), [`reference/task-brief.pdf`](reference/task-brief.pdf), [`reference/submission-checklist.pdf`](reference/submission-checklist.pdf).

### Preserved Original File SHA-256 Checksums
- `inputs/data-dictionary.csv`: `eac9ee4d3af9d31a79a2847c61a8805a36bfbd99ae00968acf6a3953d7f672e7`
- `inputs/practice-data.csv`: `2c3cc5626ea8f8bcdc7d1678011dccf015e9f2deb80d73d725d78f33e36e2d64`
- `validation-template.csv`: `559469c6637a84f024cab3552f16cf0371316e75826635384aa369fcbcae8f7e`
- `reference/learning-guide.pdf`: `292bef21557de451a2ca6af17fc0bbd490180a6de9da53ed0609feb16a04591a`
- `reference/task-brief.pdf`: `3ca3e845cbed2fb1590783ee60ac081acd2776e8525d51abaf910281acfe9c72`
- `reference/submission-checklist.pdf`: `f6ba58875a9f7fc2d1b4178d36da92b95751836e88af5cad934ce776a999e300`

---

## 10. Limitations

1. **Functional Logic Only (No Physical or Timing Modeling):** [`inputs/practice-data.csv`](inputs/practice-data.csv) specifies steady-state binary logic (`0`/`1`) only; it does not include propagation delay, setup/hold windows, clock skew, metastability, power, or transistor-level characteristics.
2. **No Clock or Sequential History in Input Data:** Because `clk` and previous-state columns are absent, sequential properties (synchronous vs. asynchronous reset release timing or registered latency) cannot be empirically inferred from the CSV alone and are stated as explicit assumptions.
3. **Synthetic / Fictional Data Only:** All records in [`inputs/practice-data.csv`](inputs/practice-data.csv) and [`inputs/synthetic_validation_cases.csv`](inputs/synthetic_validation_cases.csv) are fictional/synthetic; no credentials, personal data, or production systems are used.
4. **Text Execution Log Only (No Screenshot Image Included):** Verification evidence is captured as a reproducible CLI log in [`evidence/validation_log.txt`](evidence/validation_log.txt); no image screenshot file is included in this folder.

---

## 11. Steps to Reproduce the Work

From inside the `SWYNEX_FINAL_SUBMISSION` directory, run:

```powershell
cd SWYNEX_FINAL_SUBMISSION
python src/specify_logic_and_validate.py
```

This command re-derives the minterms from [`inputs/practice-data.csv`](inputs/practice-data.csv), regenerates [`outputs/truth_table.csv`](outputs/truth_table.csv), [`outputs/validation_results.csv`](outputs/validation_results.csv), and [`evidence/validation_log.txt`](evidence/validation_log.txt) without modifying any original files, and exits with code `0` only if all 16 truth-table rows and all 7 validation cases pass.
