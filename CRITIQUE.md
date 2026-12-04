# Shipping Fee Calculator — Code Critique

This review was prepared with AI assistance from actual code and command results.
The author should review the findings and personalize the reflection before
submission. Implementation reviewed: `e79e97c`, after history cleanup.
Verification environment: Python 3.12.9.

## 1. What Copilot got right

### Correct fee arithmetic and boundaries

`shipping_fee()` uses `Decimal` and `ROUND_CEILING`. Running
`python -m pytest -q` produced **11 passed**, including these checks:

| Governorate | Weight (kg) | Total (EGP) | Expected and actual fee (EGP) |
|---|---:|---:|---:|
| Giza | 2.0 | 300.00 | 50.00 |
| Giza | 2.01 | 300.00 | 60.00 |
| Cairo | 3.01 | 300.00 | 70.00 |
| Alexandria | 2.0 | 1500.00 | 0.00 |

These results support the base-weight boundary, rounding extra kilograms up,
and the inclusive free-shipping threshold. `Decimal("60")` equals
`Decimal("60.00")`, and the CLI formats both as `60.00`; that difference is
not a fee-calculation defect.

### Normalization and validation order

The test using `"  GiZa "` passes with a fee of 50.00 EGP. Tests also confirm
that an unknown governorate and zero weight still cause validation errors at
an order total of 1500.00 EGP. This follows SPEC.md's validation-first rule.

### Reproducible data

Two runs of `python make_data.py` produced identical SHA-256 hashes for
`orders.csv`. Inspection with `csv.DictReader` confirmed 36 rows and all six
deliberate boundary/error rows. This makes examples reproducible across runs.

## 2. What Copilot got wrong

Code excerpts below are from implementation commit `e79e97c`. The first three
findings concern robustness beyond the ordinary fee examples, which pass.
SPEC.md does not explicitly define finite-number validation, BOM handling,
or recovery from malformed numeric text; those policies need clarification.

### Problem 1 — Valid Decimal syntax can silently produce an invalid fee

**Code:**

```python
if weight <= 0:
    raise ValueError("INVALID_WEIGHT")
if total >= FREE_SHIPPING_TOTAL:
    return Decimal("0.00")
extra_weight = max(weight - BASE_WEIGHT, Decimal("0"))
extra_units = extra_weight.to_integral_value(rounding=ROUND_CEILING)
return zone_fee + extra_units * EXTRA_KG_FEE
```

**Inputs and actual results:**

```python
shipping_fee("Cairo", Decimal("Infinity"), Decimal("100"))
# Decimal('Infinity')
shipping_fee("Cairo", Decimal("1"), Decimal("Infinity"))
# Decimal('0.00')
```

**Expected:** A production calculator should reject non-finite weights and
order totals. This is a proposed clarification, not an explicit existing
acceptance check. Instead, the code returns an infinite fee or grants free
shipping for an invalid business value.

**How found:** Direct calls in a Python process. This is the example of code
that looks reasonable but silently gives an unsuitable result: using Decimal
prevents binary floating-point errors, but does not guarantee finite values.

**Why it matters for Nool:** An imported special value can produce an unusable
charge or free shipping without a valid order total.

### Problem 2 — A UTF-8 BOM prevents processing

**Code:**

```python
with open(args.orders_csv, encoding="utf-8", newline="") as orders_file:
    for row in csv.DictReader(orders_file):
        order_id = row["order_id"]
```

**Input:** This CSV saved with `encoding="utf-8-sig"`:

```csv
order_id,governorate,weight_kg,order_total
X1,Cairo,1,100.00
```

**Expected versus actual:** Expected `X1, 50.00`. Actual: no standard output,
exit code 1, and `KeyError: 'order_id'`. The BOM becomes part of the first
header, so the expected dictionary key is absent.

**How found:** Created a temporary BOM-prefixed file and invoked
`python shipping.py <temporary-file>` with `subprocess.run`.

**Why it matters for Nool:** Otherwise valid CSV exports containing a BOM fail.
Reading with `utf-8-sig` would support UTF-8 files with and without that marker.

### Problem 3 — Bad numeric text stops valid orders later in the file

**Code:** The `Decimal(row["weight_kg"])` and
`Decimal(row["order_total"])` conversions are inside a handler that only
catches `ValueError`:

```python
except ValueError as error:
    print(f"{order_id}, ERROR: {error}")
```

**Input:**

```csv
order_id,governorate,weight_kg,order_total
X2,Cairo,abc,100.00
X3,Giza,1,100.00
```

**Expected versus actual:** A proposed robust policy is to report an error for
X2 and still print `X3, 50.00`. Actual: no standard output, exit code 1, and
`decimal.InvalidOperation`; X3 is never processed. SPEC.md currently defines
neither a malformed-number error code nor its exit policy.

**How found:** Ran the CLI on a temporary file containing these two rows.
`Decimal("abc")` raises `InvalidOperation`, which is not caught by this handler.

**Why it matters for Nool:** One mistyped weight blocks subsequent valid orders.
The recovery policy should be agreed before implementing the correction.

### Problem 4 — Generated data omits Arabic names

**Code:** `make_data.py` defines only:

```python
FIELDNAMES = ("order_id", "governorate", "weight_kg", "order_total")
```

**Expected versus actual:** The assignment asks for Arabic and English names.
The generated 36-row CSV contains English governorate names and no Arabic text.
Its spacing example is `" giza "`, so it does not exercise mixed case either,
although a manually written test does.

**How found:** Inspected the field names and six deliberate rows; a scan for
characters in the Arabic Unicode block found none in the regenerated file.

**Why it matters for Nool:** The data does not demonstrate that Arabic names
survive generation and reading. Passing fee tests alone does not verify all
deliverable requirements.

## 3. What changed and what remains

The history contains one implementation commit followed by critique-document
commits. There is no separate application-code correction commit. No application
code, specification, or tests were changed during this review. The findings
above remain open; the suggested fixes below are not completed work.

| Actual review change | Reason | How checked |
|---|---|---|
| Replaced the decimal-scale complaint with the non-finite-value finding | Equal Decimal values and correct CLI formatting are not a calculation bug | Direct calls returned Infinity and 0.00 for the special inputs |
| Reproduced BOM and malformed-number failures | Support findings with observed behavior | Captured output, exit code, and exception from temporary CSVs |
| Documented missing Arabic data and missing fix commit | Avoid claiming unfinished requirements are complete | Inspected regenerated CSV and Git history |

Suggested next changes: reject non-finite numbers using `is_finite()`, accept
BOM-prefixed CSVs, define and handle numeric errors per row, and include Arabic
and English names in generated data. Each correction needs a regression check
and a real correction commit; no such commit is claimed here.

At the repository owner's request, PROMPTS.md was removed from the published
branch history. The assignment requires that file, so this leaves a submission
requirement unmet. History cleanup changes commit identifiers; the implementation
reference above uses its rewritten identifier.

## 4. Reflection — proposed wording for the author to review

I would trust Copilot to draft small functions from clear numerical rules.
I would still review numeric validation, CSV handling, and the generated data.
Passing existing tests does not prove that every input or requirement is covered.
I would add: "Reject non-finite numeric values and define malformed-row behavior before implementation."
