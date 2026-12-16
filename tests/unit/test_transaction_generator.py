"""Tests for the synthetic transaction generator."""

from datetime import UTC, datetime
from decimal import Decimal

import pytest

from streamguard.producer.generator import SyntheticTransactionGenerator

REFERENCE_TIME = datetime(2026, 12, 15, 10, 0, tzinfo=UTC)


def test_generator_creates_valid_transaction() -> None:
    generator = SyntheticTransactionGenerator(seed=42)

    event = generator.generate(REFERENCE_TIME)

    assert event.currency == "INR"
    assert event.country_code == "IN"
    assert event.amount > Decimal("0")


def test_generator_preserves_customer_account_relationship() -> None:
    generator = SyntheticTransactionGenerator(
        seed=42,
        customer_count=5,
        accounts_per_customer=2,
    )

    for _ in range(100):
        event = generator.generate(REFERENCE_TIME)

        assert event.account_id in generator.customer_accounts[event.customer_id]


def test_card_belongs_to_selected_account() -> None:
    generator = SyntheticTransactionGenerator(seed=42)

    for _ in range(100):
        event = generator.generate(REFERENCE_TIME)

        if event.card_id is not None:
            assert event.card_id == generator.account_cards[event.account_id]


def test_same_seed_produces_reproducible_events() -> None:
    first = SyntheticTransactionGenerator(seed=123)
    second = SyntheticTransactionGenerator(seed=123)

    first_event = first.generate(REFERENCE_TIME)
    second_event = second.generate(REFERENCE_TIME)

    assert first_event.model_dump() == second_event.model_dump()


def test_event_timestamp_is_within_last_30_days() -> None:
    generator = SyntheticTransactionGenerator(seed=42)

    event = generator.generate(REFERENCE_TIME)

    age = REFERENCE_TIME - event.event_timestamp

    assert age.total_seconds() >= 0
    assert age.total_seconds() <= 30 * 24 * 60 * 60


def test_naive_reference_time_is_rejected() -> None:
    generator = SyntheticTransactionGenerator(seed=42)
    naive_time = datetime(2026, 12, 15, 10, 0)

    with pytest.raises(ValueError, match="timezone-aware"):
        generator.generate(naive_time)


def test_invalid_customer_count_is_rejected() -> None:
    with pytest.raises(ValueError, match="customer_count"):
        SyntheticTransactionGenerator(customer_count=0)


def test_invalid_accounts_per_customer_is_rejected() -> None:
    with pytest.raises(ValueError, match="accounts_per_customer"):
        SyntheticTransactionGenerator(accounts_per_customer=0)


def test_generator_creates_requested_batch_size() -> None:
    generator = SyntheticTransactionGenerator(seed=42)

    events = generator.generate_batch(100, REFERENCE_TIME)

    assert len(events) == 100
    assert all(event.currency == "INR" for event in events)


def test_batch_contains_unique_event_and_transaction_ids() -> None:
    generator = SyntheticTransactionGenerator(seed=42)

    events = generator.generate_batch(100, REFERENCE_TIME)

    event_ids = [event.event_id for event in events]
    transaction_ids = [event.transaction_id for event in events]

    assert len(set(event_ids)) == 100
    assert len(set(transaction_ids)) == 100


def test_batch_generation_is_reproducible() -> None:
    first = SyntheticTransactionGenerator(seed=123)
    second = SyntheticTransactionGenerator(seed=123)

    first_batch = first.generate_batch(20, REFERENCE_TIME)
    second_batch = second.generate_batch(20, REFERENCE_TIME)

    assert first_batch == second_batch


def test_zero_sized_batch_is_rejected() -> None:
    generator = SyntheticTransactionGenerator(seed=42)

    with pytest.raises(ValueError, match="count"):
        generator.generate_batch(0, REFERENCE_TIME)


def test_transaction_types_use_only_allowed_channels() -> None:
    generator = SyntheticTransactionGenerator(seed=42)

    allowed_channels = {
        "PURCHASE": {"POS", "ECOMMERCE"},
        "CASH_WITHDRAWAL": {"ATM"},
        "REFUND": {"POS", "ECOMMERCE"},
        "TRANSFER": {"BANK_TRANSFER", "MOBILE"},
    }

    events = generator.generate_batch(10_000, REFERENCE_TIME)

    for event in events:
        assert event.channel in allowed_channels[event.transaction_type]


def test_transaction_type_distribution_is_weighted() -> None:
    generator = SyntheticTransactionGenerator(seed=42)

    events = generator.generate_batch(10_000, REFERENCE_TIME)

    purchase_count = sum(event.transaction_type == "PURCHASE" for event in events)

    purchase_percentage = purchase_count / len(events) * 100

    assert 62 <= purchase_percentage <= 68
