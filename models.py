from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class CardData:
    token_id: str
    name: str | None = None
    current_price: float | None = None
    last_sale_price: float | None = None
    owner: str | None = None
    pack_slug: str | None = None
    rarity: str | None = None
    image_url: str | None = None
    is_listed: bool | None = None
    activities: list[dict[str, Any]] = field(default_factory=list)
    price_history: list[dict[str, Any]] = field(default_factory=list)
    raw_data: dict[str, Any] | str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PackData:
    slug: str
    name: str | None = None
    card_count: int | None = None
    floor_price: float | None = None
    average_price: float | None = None
    market_cap: float | None = None
    cards: list[dict[str, Any]] = field(default_factory=list)
    price_history: list[dict[str, Any]] = field(default_factory=list)
    raw_data: dict[str, Any] | str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
