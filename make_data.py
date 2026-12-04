import csv
import random
from pathlib import Path


GOVERNORATES = (
    "Cairo",
    "Giza",
    "Alexandria",
    "Qalyubia",
    "Sharqia",
    "Gharbia",
    "Dakahlia",
    "Beheira",
    "Monufia",
    "Aswan",
    "Luxor",
    "Qena",
    "Sohag",
    "Assiut",
    "Minya",
    "Red Sea",
    "Matrouh",
)

WEIGHTS_KG = ("0.5", "1.0", "1.5", "2.0", "2.5", "3.0", "5.0")
ORDER_TOTALS = ("100.00", "250.00", "500.00", "1200.00", "1499.99")
FIELDNAMES = ("order_id", "governorate", "weight_kg", "order_total")


def main():
    random.seed(42)
    rows = []

    for order_number in range(1, 31):
        rows.append(
            {
                "order_id": f"ORD-{order_number:03}",
                "governorate": random.choice(GOVERNORATES),
                "weight_kg": random.choice(WEIGHTS_KG),
                "order_total": random.choice(ORDER_TOTALS),
            }
        )

    rows.extend(
        (
            {
                "order_id": "ORD-031",
                "governorate": "Cairo",
                "weight_kg": "2.0",
                "order_total": "300.00",
            },
            {
                "order_id": "ORD-032",
                "governorate": "Giza",
                "weight_kg": "2.01",
                "order_total": "300.00",
            },
            {
                "order_id": "ORD-033",
                "governorate": "Alexandria",
                "weight_kg": "1.0",
                "order_total": "1500.00",
            },
            {
                "order_id": "ORD-034",
                "governorate": " giza ",
                "weight_kg": "1.5",
                "order_total": "100.00",
            },
            {
                "order_id": "ORD-035",
                "governorate": "Paris",
                "weight_kg": "1.0",
                "order_total": "100.00",
            },
            {
                "order_id": "ORD-036",
                "governorate": "Cairo",
                "weight_kg": "0",
                "order_total": "100.00",
            },
        )
    )

    output_path = Path(__file__).resolve().with_name("orders.csv")
    with output_path.open("w", encoding="utf-8", newline="") as orders_file:
        writer = csv.DictWriter(orders_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
