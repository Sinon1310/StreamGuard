"""Synthetic banking transaction event generator."""

import random
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import UUID

from streamguard.producer.events import TransactionEvent

TRANSACTION_TYPE_WEIGHTS = {
    "PURCHASE": 65,
    "CASH_WITHDRAWAL": 10,
    "REFUND": 5,
    "TRANSFER": 20,
}

CHANNEL_WEIGHTS = {
    "PURCHASE": (
        ("POS", 45),
        ("ECOMMERCE", 55),
    ),
    "CASH_WITHDRAWAL": (("ATM", 100),),
    "REFUND": (
        ("POS", 40),
        ("ECOMMERCE", 60),
    ),
    "TRANSFER": (
        ("BANK_TRANSFER", 70),
        ("MOBILE", 30),
    ),
}

MERCHANT_CATEGORIES = (
    "GROCERY",
    "FUEL",
    "RESTAURANT",
    "TRAVEL",
    "ELECTRONICS",
    "ENTERTAINMENT",
)


class SyntheticTransactionGenerator:
    """Generate synthetic transactions with consistent banking relationships."""

    def __init__(
        self,
        seed: int | None = None,
        customer_count: int = 200,
        accounts_per_customer: int = 2,
    ) -> None:
        if customer_count < 1:
            raise ValueError("customer_count must be at least 1")

        if accounts_per_customer < 1:
            raise ValueError("accounts_per_customer must be at least 1")

        self.rng = random.Random(seed)

        self.customer_accounts: dict[str, list[str]] = {}
        self.account_cards: dict[str, str] = {}

        for customer_number in range(1, customer_count + 1):
            customer_id = f"CUST_{customer_number:04d}"
            self.customer_accounts[customer_id] = []

            for account_number in range(1, accounts_per_customer + 1):
                account_id = f"ACC_{customer_number:04d}_{account_number:02d}"
                card_id = f"CARD_{customer_number:04d}_{account_number:02d}"

                self.customer_accounts[customer_id].append(account_id)
                self.account_cards[account_id] = card_id

    def _generate_uuid(self) -> UUID:
        """Generate a reproducible UUID using the configured random generator."""
        return UUID(int=self.rng.getrandbits(128), version=4)

    def generate(
        self,
        reference_time: datetime | None = None,
    ) -> TransactionEvent:
        """Generate one validated transaction with consistent entity relationships."""

        now = reference_time or datetime.now(UTC)

        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError("reference_time must be timezone-aware")

        customer_id = self.rng.choice(list(self.customer_accounts))
        account_id = self.rng.choice(self.customer_accounts[customer_id])

        transaction_type = self.rng.choices(
            population=list(TRANSACTION_TYPE_WEIGHTS.keys()),
            weights=list(TRANSACTION_TYPE_WEIGHTS.values()),
            k=1,
        )[0]

        available_channels = CHANNEL_WEIGHTS[transaction_type]

        channel = self.rng.choices(
            population=[item[0] for item in available_channels],
            weights=[item[1] for item in available_channels],
            k=1,
        )[0]

        uses_card = channel in ("POS", "ECOMMERCE", "ATM")
        is_merchant_transaction = channel in ("POS", "ECOMMERCE")

        amount = Decimal(self.rng.randint(100, 250000)) / Decimal("100")

        event_timestamp = now - timedelta(seconds=self.rng.randint(0, 30 * 24 * 60 * 60))

        payload = {
            "event_id": self._generate_uuid(),
            "transaction_id": self._generate_uuid(),
            "customer_id": customer_id,
            "account_id": account_id,
            "card_id": self.account_cards[account_id] if uses_card else None,
            "amount": amount,
            "currency": "INR",
            "transaction_type": transaction_type,
            "merchant_id": (
                f"MERCH_{self.rng.randint(1, 50):03d}" if is_merchant_transaction else None
            ),
            "merchant_category": (
                self.rng.choice(MERCHANT_CATEGORIES) if is_merchant_transaction else None
            ),
            "channel": channel,
            "country_code": "IN",
            "event_timestamp": event_timestamp,
            "ingestion_timestamp": now,
        }

        return TransactionEvent.model_validate(payload)

    def generate_batch(
        self,
        count: int,
        reference_time: datetime | None = None,
    ) -> list[TransactionEvent]:
        """Generate a batch of synthetic transaction events."""

        if count < 1:
            raise ValueError("count must be at least 1")

        return [self.generate(reference_time=reference_time) for _ in range(count)]
