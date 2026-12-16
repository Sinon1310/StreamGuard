"""Transaction event contracts used throughout StreamGuard."""

from datetime import UTC, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TransactionEvent(BaseModel):
    """Validated representation of a synthetic banking transaction."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    event_id: UUID
    event_version: Literal["1.0"] = "1.0"

    transaction_id: UUID
    customer_id: str = Field(min_length=1, max_length=64)
    account_id: str = Field(min_length=1, max_length=64)
    card_id: str | None = Field(default=None, max_length=64)

    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    transaction_type: Literal["PURCHASE", "CASH_WITHDRAWAL", "REFUND", "TRANSFER"]

    merchant_id: str | None = Field(default=None, max_length=64)
    merchant_category: str | None = Field(default=None, max_length=64)

    channel: Literal["POS", "ECOMMERCE", "ATM", "MOBILE", "BANK_TRANSFER"]

    country_code: str = Field(pattern=r"^[A-Z]{2}$")

    event_timestamp: datetime
    ingestion_timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
