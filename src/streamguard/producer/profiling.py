"""Profiling utilities for synthetic transaction datasets."""

import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from typing import Any


def load_transactions(file_path: Path) -> list[dict[str, Any]]:
    """Load transaction records from a JSON Lines file."""

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def profile_transactions(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate summary statistics for a transaction dataset."""

    if not records:
        raise ValueError("Cannot profile an empty transaction dataset")

    amounts = [Decimal(record["amount"]) for record in records]

    transaction_types = Counter(record["transaction_type"] for record in records)

    channels = Counter(record["channel"] for record in records)

    customer_ids = {record["customer_id"] for record in records}
    account_ids = {record["account_id"] for record in records}
    merchant_ids = {
        record["merchant_id"] for record in records if record["merchant_id"] is not None
    }

    event_timestamps = [record["event_timestamp"] for record in records]

    return {
        "total_transactions": len(records),
        "unique_customers": len(customer_ids),
        "unique_accounts": len(account_ids),
        "unique_merchants": len(merchant_ids),
        "total_amount": sum(amounts),
        "average_amount": sum(amounts) / len(amounts),
        "minimum_amount": min(amounts),
        "maximum_amount": max(amounts),
        "transaction_types": dict(transaction_types),
        "channels": dict(channels),
        "earliest_event": min(event_timestamps),
        "latest_event": max(event_timestamps),
    }


def main() -> None:
    """Load and display a transaction dataset profile."""

    project_root = Path(__file__).resolve().parents[3]
    dataset_path = project_root / "data" / "generated" / "transactions.jsonl"

    records = load_transactions(dataset_path)
    profile = profile_transactions(records)

    print("\n" + "=" * 50)
    print("       STREAMGUARD — DATASET PROFILE")
    print("=" * 50)

    print(f"\nTotal transactions:  {profile['total_transactions']:,}")
    print(f"Unique customers:    {profile['unique_customers']:,}")
    print(f"Unique accounts:     {profile['unique_accounts']:,}")
    print(f"Unique merchants:    {profile['unique_merchants']:,}")

    print("\nFINANCIAL SUMMARY")
    print("-" * 30)
    print(f"Total amount:        INR {profile['total_amount']:,.2f}")
    print(f"Average amount:      INR {profile['average_amount']:,.2f}")
    print(f"Minimum amount:      INR {profile['minimum_amount']:,.2f}")
    print(f"Maximum amount:      INR {profile['maximum_amount']:,.2f}")

    print("\nTRANSACTION TYPES")
    print("-" * 30)
    for transaction_type, count in sorted(profile["transaction_types"].items()):
        percentage = count / profile["total_transactions"] * 100
        print(f"{transaction_type:<20} {count:>6,} ({percentage:>5.1f}%)")

    print("\nCHANNEL DISTRIBUTION")
    print("-" * 30)
    for channel, count in sorted(profile["channels"].items()):
        percentage = count / profile["total_transactions"] * 100
        print(f"{channel:<20} {count:>6,} ({percentage:>5.1f}%)")

    print("\nEVENT TIME RANGE")
    print("-" * 30)
    print(f"Earliest: {profile['earliest_event']}")
    print(f"Latest:   {profile['latest_event']}")

    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()
