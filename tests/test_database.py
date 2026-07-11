from pathlib import Path

from database.connection import DatabaseManager
from database.repository import RenaissRepository


def make_repo(tmp_path: Path) -> RenaissRepository:
    return RenaissRepository(DatabaseManager(tmp_path / "test.db"))


def sample_card() -> dict:
    return {
        "token_id": "101",
        "name": "Aether Dragon",
        "current_price": 50.0,
        "owner": "0xabc",
        "pack_slug": "genesis",
        "rarity": "Legendary",
        "is_listed": True,
        "price_history": [
            {"timestamp": "2026-07-10T00:00:00Z", "price": 45.0},
            {"timestamp": "2026-07-11T00:00:00Z", "price": 50.0},
        ],
        "activities": [],
        "raw_data": {"source": "test"},
    }


def test_sqlite_write_and_read(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    repo.save_card(sample_card(), captured_at="2026-07-11T01:00:00Z")
    frame = repo.get_card_price_history("101")
    assert not frame.empty
    assert set(frame["price"].tolist()) == {45.0, 50.0}
    counts = repo.table_counts()
    assert counts["cards"] == 1
    assert counts["card_price_snapshots"] == 3


def test_duplicate_activity_is_deduplicated(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    card = sample_card()
    repo.save_card(card)
    activity = {
        "activity_id": "sale-1",
        "type": "sale",
        "timestamp": "2026-07-11T00:00:00Z",
        "price": 50.0,
        "from_owner": "0x1",
        "to_owner": "0x2",
    }
    assert repo.save_activities("101", [activity]) == 1
    assert repo.save_activities("101", [activity]) == 0
    assert repo.table_counts()["card_activities"] == 1


def test_duplicate_activity_without_explicit_id(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    repo.save_card(sample_card())
    activity = {
        "type": "sale",
        "timestamp": "2026-07-11T00:00:00Z",
        "price": 50.0,
        "from_owner": "0x1",
        "to_owner": "0x2",
    }
    repo.save_activities("101", [activity, activity])
    assert repo.table_counts()["card_activities"] == 1
