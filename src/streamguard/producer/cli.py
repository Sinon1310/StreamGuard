"""Command-line interface for generating synthetic transaction datasets."""

import argparse
import json
from pathlib import Path

from streamguard.producer.generator import SyntheticTransactionGenerator

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "generated" / "transactions.jsonl"


def generate_dataset(
    count: int,
    seed: int,
    output_path: Path,
) -> int:
    """Generate synthetic transactions and write them as JSON Lines."""

    generator = SyntheticTransactionGenerator(seed=seed)
    events = generator.generate_batch(count=count)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as output_file:
        for event in events:
            record = event.model_dump(mode="json")
            output_file.write(json.dumps(record) + "\n")

    return len(events)


def main() -> None:
    """Parse CLI arguments and generate a transaction dataset."""

    parser = argparse.ArgumentParser(description="Generate synthetic banking transaction data.")

    parser.add_argument(
        "--count",
        type=int,
        default=10_000,
        help="Number of transactions to generate (default: 10000).",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible generation (default: 42).",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output JSONL file path.",
    )

    args = parser.parse_args()

    if args.count < 1:
        parser.error("--count must be at least 1")

    generated_count = generate_dataset(
        count=args.count,
        seed=args.seed,
        output_path=args.output,
    )

    print(f"Successfully generated {generated_count:,} transactions.")
    print(f"Output file: {args.output.resolve()}")


if __name__ == "__main__":
    main()
