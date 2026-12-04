# weak-04-iti

Weak-04 task data generator, specification, and shipping fee calculator.

## Shipping fee calculator

Calculate shipping fees from an orders CSV using the rules in [SPEC.md](SPEC.md).
The module and data generator use only the Python standard library.

## Generate the dataset

From this directory, run:

```shell
python make_data.py
```

This writes `orders.csv` as UTF-8. It contains 30 deterministic random orders
and six deliberately preserved edge-case rows.

## Run the module

```shell
python shipping.py orders.csv
```

The command prints one `order_id, fee` line per row, with fees formatted to
two decimal places, or an `ERROR` code for invalid rows.

## Run the tests

Install pytest if it is not already available, then run:

```shell
python -m pytest
```
