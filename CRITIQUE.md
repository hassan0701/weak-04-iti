# Critique

> This is an AI-assisted draft. Review it and rewrite the reflection in your
> own words before submitting.

## What worked

- The fee uses `Decimal` and rounds extra weight up. `python -m pytest -q`
  passed all 11 tests, including the 2.0, 2.01, and 3.01 kg cases.
- Validation runs before free shipping. Tests passed for an unknown place and
  zero weight when the total was 1500.00.
- Two runs of `make_data.py` produced identical SHA-256 hashes. The CSV had
  the requested edge-case rows.

## Problems found

### 1. Direct results do not always show two decimal places

- **Code:** [shipping.py](./shipping.py#L42) returns the fee without setting
  its decimal scale.
- **Input:** `shipping_fee("Cairo", Decimal("2.001"), Decimal("100"))`
- **Expected / got:** Expected display `60.00`; the function returns
  `Decimal("60")`. These compare as equal, and the CLI displays `60.00`.
- **How found:** Printed `repr()`, `str()`, and two-decimal formatting.
- **Why it matters:** A caller displaying the returned value directly may show
  inconsistent money formatting.

### 2. A UTF-8 BOM makes the CSV fail

- **Code:** [shipping.py](./shipping.py#L50) opens the file with `utf-8`.
- **Input:** A BOM-prefixed CSV with row `X1,Cairo,1,100.00`.
- **Expected / got:** Expected `X1, 50.00`; instead the command prints nothing,
  exits with code 1, and raises `KeyError: 'order_id'`.
- **How found:** Ran the command on a BOM-prefixed temporary CSV.
- **Why it matters:** CSVs saved with a UTF-8 BOM cannot be read.

### 3. Bad number text stops the command

- **Code:** [shipping.py](./shipping.py#L54)–[shipping.py](./shipping.py#L60)
  catches `ValueError`, but `Decimal("abc")` raises `InvalidOperation`.
- **Input:** `X2,Cairo,abc,100.00`
- **Expected / got:** The spec does not define an error code for this input.
  The command instead exits with code 1 and prints a traceback.
- **How found:** Ran the command on a temporary CSV containing that row.
- **Why it matters:** One malformed number stops processing the file.

## What changed

- No changes were made to `shipping.py` or the tests after the initial
  implementation. The issues above are still present.
- The README uses `python -m pytest` because bare `pytest` could not import
  `shipping` in this environment. `python -m pytest -q` passed 11 tests.
- Commit `f30242a` contains the initial implementation. There is no separate
  fix commit; `5aa1430` is a merge commit.

## Reflection — rewrite in your own words

Copilot helped turn the fee rules into code and boundary tests. I would check
file handling and malformed input myself. I would add rules for BOM files and
bad numbers to the spec, then write tests for them.
