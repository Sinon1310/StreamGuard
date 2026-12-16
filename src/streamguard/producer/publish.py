"""Publish synthetic transaction events to Redpanda."""

import argparse

from streamguard.producer.generator import SyntheticTransactionGenerator
from streamguard.producer.kafka_producer import TransactionKafkaProducer


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish synthetic transactions to Redpanda.")
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--bootstrap-servers", default="localhost:19092")

    args = parser.parse_args()

    if args.count < 1:
        parser.error("--count must be at least 1")

    generator = SyntheticTransactionGenerator(seed=args.seed)
    producer = TransactionKafkaProducer(bootstrap_servers=args.bootstrap_servers)

    try:
        events = generator.generate_batch(args.count)

        for event in events:
            producer.publish(event)

        producer.close()

    except Exception:
        raise

    print(f"Published {producer.delivered_count} of {args.count} transactions.")


if __name__ == "__main__":
    main()
