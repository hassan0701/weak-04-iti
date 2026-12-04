# Code review: Nool shipping fee calculator

> Evidence-based review draft prepared with Copilot assistance. The assignment
> asks for a personal critique; review and personalize the reflection before
> submitting it.

## What Copilot got right

1. **The weight boundary calculation uses decimal ceiling.** The parametrized
   tests passed for 2.0 kg, 2.01 kg, and 3.01 kg; `python -m pytest -q`
   reported 11 passed. The CLI also printed `ORD-032, 60.00`.
2. **Validation happens before free shipping.** The test
   `test_validation_precedes_free_shipping` passed for an unknown governorate
   and zero weight when the total was 1500.00.
3. **The generated input was reproducible and retained the requested cases.**
   Running `make_data.py` twice in an isolated temporary directory produced
   identical SHA-256 hashes, and the CSV included the 2.0, 2.01, 1500.00,
   unknown-governorate, and zero-weight rows.

## What Copilot got wrong

### 1. Direct fee results do not consistently carry two decimal places

| Field | Finding |
|---|---|
| Problem | The calculation returns a `Decimal` whose exponent is not consistently cents. |
| Code | [shipping.py](./shipping.py#L42) returns `zone_fee + extra_units * EXTRA_KG_FEE` without quantizing the result. |
| Input | `shipping_fee("Cairo", Decimal("2.001"), Decimal("100"))` |
| Expected vs got | Expected display scale: `Decimal("60.00")`; got `Decimal("60")` (`str()` is `"60"`). They compare numerically equal, and the CLI formats this as `60.00`. |
| How found | Ran the probe against the function and printed `repr()`, `str()`, and `.2f` formatting. |
| Why it matters | Callers using the returned `Decimal` directly for display see inconsistent monetary precision. The existing equality assertions do not check the exponent. |

### 2. A UTF-8 BOM in the CSV header stops the command

| Field | Finding |
|---|---|
| Problem | The CSV reader does not account for a UTF-8 BOM. |
| Code | [shipping.py](./shipping.py#L50) opens with `encoding="utf-8"`; the BOM remains attached to the first header name. |
| Input | UTF-8-BOM CSV containing `order_id,governorate,weight_kg,order_total` and row `X1,Cairo,1,100.00`. |
| Expected vs got | Expected row output: `X1, 50.00`; got no output, exit code 1, and `KeyError: 'order_id'`. |
| How found | Wrote a BOM-prefixed CSV in a temporary directory and ran `python shipping.py <file>`. |
| Why it matters | A UTF-8 CSV saved with a BOM (for example, by spreadsheet software) cannot be processed. |

### 3. Malformed numeric text aborts the whole command

| Field | Finding |
|---|---|
| Problem | `Decimal()` parsing failures are not handled by the CLI's `ValueError` handler. |
| Code | [shipping.py](./shipping.py#L54)–[shipping.py](./shipping.py#L60) converts the CSV values inside a `try` that catches only `ValueError`. |
| Input | CSV row `X2,Cairo,abc,100.00`. |
| Expected vs got | The spec does not define an error code for malformed numbers. The observed behavior is no row output, exit code 1, and `decimal.InvalidOperation` traceback; later rows are not processed. |
| How found | Ran the CLI with that row in a temporary CSV. |
| Why it matters | One malformed numeric value terminates processing instead of producing a controlled per-row outcome. The spec should define the intended error policy. |

## What had to change

| # | Change | Why | How checked | Commit |
|---|---|---|---|---|
| 1 | No post-generation changes were made to `shipping.py` or the tests. | The earlier follow-up was limited to data verification; the findings above remain unresolved. | The reproductions above show the current behavior. | None |
| 2 | The README test command uses `python -m pytest`. | The bare `pytest` entry point failed to import `shipping` in this environment. | `python -m pytest -q`: 11 passed. | `f30242a` |

The initial implementation is in commit `f30242a`. The current history has no
separate correction commit; `5aa1430` is a merge commit, not a code fix. Thus,
the required generated-version-then-fix commit sequence was not completed.

## Reflection draft

Copilot was useful for translating the written fee rules into Decimal-based
calculation and boundary tests. I would not rely on generated code's CSV
handling without probing file encodings and malformed values. I would add an
explicit BOM policy and malformed-number behavior to the spec, then test both.
This reflection is AI-assisted and should be rewritten in my own words before
submission.
