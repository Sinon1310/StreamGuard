"""Tests for the StreamGuard transaction event contract."""

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from uuid import uuid4

import pytest
from pydantic import ValidationError

from streamguard.producer.events import TransactionEvent


@pytest.fixture
def valid_transaction() -> dict[str, Any]:
    """Return a valid synthetic transaction payload."""
    return {
        "event_id": uuid4(),
        "transaction_id": uuid4(),
        "customer_id": "CUST_001",
        "account_id": "ACC_001",
        "card_id": "CARD_001",
        "amount": Decimal("2500.00"),
        "currency": "INR",
        "transaction_type": "PURCHASE",
        "merchant_id": "MERCH_001",
        "merchant_category": "GROCERY",
        "channel": "POS",
        "country_code": "IN",
        "event_timestamp": datetime.now(UTC),
    }


def test_valid_transaction_is_created(valid_transaction: dict[str, Any]) -> None:
    event = TransactionEvent.model_validate(valid_transaction)

    assert event.customer_id == "CUST_001"
    assert event.amount == Decimal("2500.00")
    assert event.currency == "INR"


def test_ingestion_timestamp_is_generated(valid_transaction: dict[str, Any]) -> None:
    event = TransactionEvent.model_validate(valid_transaction)

    assert event.ingestion_timestamp is not None


def test_negative_amount_is_rejected(valid_transaction: dict[str, Any]) -> None:
    valid_transaction["amount"] = Decimal("-100.00")

    with pytest.raises(ValidationError):
        TransactionEvent.model_validate(valid_transaction)


def test_invalid_currency_is_rejected(valid_transaction: dict[str, Any]) -> None:
    valid_transaction["currency"] = "inr"

    with pytest.raises(ValidationError):
        TransactionEvent.model_validate(valid_transaction)


def test_invalid_transaction_type_is_rejected(
    valid_transaction: dict[str, Any],
) -> None:
    valid_transaction["transaction_type"] = "UNKNOWN"

    with pytest.raises(ValidationError):
        TransactionEvent.model_validate(valid_transaction)


def test_unexpected_field_is_rejected(valid_transaction: dict[str, Any]) -> None:
    valid_transaction["unexpected_field"] = "invalid"

    with pytest.raises(ValidationError):
        TransactionEvent.model_validate(valid_transaction)


def test_event_is_immutable(valid_transaction: dict[str, Any]) -> None:
    event = TransactionEvent.model_validate(valid_transaction)

    with pytest.raises(ValidationError):
        event.amount = Decimal("500.00")
