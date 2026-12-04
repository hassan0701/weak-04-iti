# Shipping Fee Calculator (Nool)

## What it does

Given a governorate, parcel weight in kg, and order total in EGP, calculate
the shipping fee. The command-line module reads `orders.csv` and prints one
result per order.

## Input and output

- Input CSV columns: `order_id`, `governorate`, `weight_kg`, `order_total`
- Output: `order_id, fee` with two decimal places, or
  `order_id, ERROR: <code>`

## Rules

- Zone 1: Cairo and Giza, base fee 50 EGP.
- Zone 2: Alexandria, Qalyubia, Sharqia, Gharbia, Dakahlia, Beheira, and
  Monufia, base fee 65 EGP.
- Zone 3: Aswan, Luxor, Qena, Sohag, Assiut, Minya, Red Sea, and Matrouh,
  base fee 85 EGP.
- Governorate matching ignores case and surrounding whitespace. Other names
  produce `UNKNOWN_GOVERNORATE`.
- The base fee covers up to 2 kg. Each additional kg or part of a kg adds
  10 EGP.
- An order total of at least 1500.00 EGP makes shipping free.
- Weight must be greater than zero; otherwise return `INVALID_WEIGHT`.
- Validate the governorate and weight before applying the free-shipping rule.
- Use `Decimal` for weights and money, never binary floating point.
- Read and write files as UTF-8.

## Edge cases

| Governorate | Weight | Total | Expected |
|---|---:|---:|---:|
| Giza | 2.0 | 300.00 | 50.00 |
| Giza | 2.01 | 300.00 | 60.00 |
| Cairo | 3.01 | 300.00 | 70.00 |
| Alexandria | 2.0 | 1500.00 | 0.00 |
| Aswan | 5.0 | 1499.99 | 115.00 |
| `  GiZa ` | 1.5 | 100.00 | 50.00 |
| Beheira | 4.5 | 800.00 | 95.00 |
| Paris | 1.0 | 100.00 | `UNKNOWN_GOVERNORATE` |
| Cairo | 0 | 100.00 | `INVALID_WEIGHT` |
