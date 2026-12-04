import argparse
import csv
from decimal import Decimal, ROUND_CEILING


ZONES = {
    "cairo": Decimal("50"),
    "giza": Decimal("50"),
    "alexandria": Decimal("65"),
    "qalyubia": Decimal("65"),
    "sharqia": Decimal("65"),
    "gharbia": Decimal("65"),
    "dakahlia": Decimal("65"),
    "beheira": Decimal("65"),
    "monufia": Decimal("65"),
    "aswan": Decimal("85"),
    "luxor": Decimal("85"),
    "qena": Decimal("85"),
    "sohag": Decimal("85"),
    "assiut": Decimal("85"),
    "minya": Decimal("85"),
    "red sea": Decimal("85"),
    "matrouh": Decimal("85"),
}
BASE_WEIGHT = Decimal("2")
EXTRA_KG_FEE = Decimal("10")
FREE_SHIPPING_TOTAL = Decimal("1500.00")


def shipping_fee(governorate: str, weight: Decimal, total: Decimal) -> Decimal:
    """Return the shipping fee, or raise ValueError with the spec error code."""
    zone_fee = ZONES.get(governorate.strip().casefold())
    if zone_fee is None:
        raise ValueError("UNKNOWN_GOVERNORATE")
    if weight <= 0:
        raise ValueError("INVALID_WEIGHT")
    if total >= FREE_SHIPPING_TOTAL:
        return Decimal("0.00")

    extra_weight = max(weight - BASE_WEIGHT, Decimal("0"))
    extra_units = extra_weight.to_integral_value(rounding=ROUND_CEILING)
    return zone_fee + extra_units * EXTRA_KG_FEE


def main() -> None:
    parser = argparse.ArgumentParser(description="Calculate shipping fees from an orders CSV.")
    parser.add_argument("orders_csv", help="Path to orders.csv")
    args = parser.parse_args()

    with open(args.orders_csv, encoding="utf-8", newline="") as orders_file:
        for row in csv.DictReader(orders_file):
            order_id = row["order_id"]
            try:
                fee = shipping_fee(
                    row["governorate"],
                    Decimal(row["weight_kg"]),
                    Decimal(row["order_total"]),
                )
            except ValueError as error:
                print(f"{order_id}, ERROR: {error}")
            else:
                print(f"{order_id}, {fee:.2f}")


if __name__ == "__main__":
    main()
