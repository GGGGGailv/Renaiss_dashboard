from pathlib import Path

from parsers.card_parser import parse_card_output
from parsers.marketplace_parser import parse_marketplace_output
from parsers.pack_parser import parse_pack_list_output

SAMPLES = Path(__file__).parent / "sample_outputs"


def read(name: str) -> str:
    return (SAMPLES / name).read_text(encoding="utf-8")


def test_marketplace_json_output() -> None:
    result = parse_marketplace_output(read("marketplace.json"))
    assert result["parse_mode"] == "json"
    assert len(result["cards"]) == 2
    assert result["cards"][0]["token_id"] == "101"
    assert result["cards"][0]["current_price"] == 50.25
    assert result["summary"]["volume_24h"] == 42.5


def test_card_json_output() -> None:
    result = parse_card_output(read("card.json"))
    assert result["token_id"] == "101"
    assert result["name"] == "Aether Dragon"
    assert result["is_listed"] is True
    assert len(result["activities"]) == 1
    assert len(result["price_history"]) >= 2


def test_card_text_output() -> None:
    result = parse_card_output(read("card_text.txt"))
    assert result["parse_mode"] == "text"
    assert result["token_id"] == "101"
    assert result["current_price"] == 50.25
    assert len(result["activities"]) == 2
    assert len(result["price_history"]) == 2


def test_marketplace_text_output() -> None:
    result = parse_marketplace_output(read("marketplace_text.txt"))
    assert result["parse_mode"] == "text"
    assert len(result["cards"]) == 2
    assert result["cards"][1]["is_listed"] is False


def test_empty_output_is_safe() -> None:
    market = parse_marketplace_output("")
    card = parse_card_output("   ")
    assert market["cards"] == []
    assert market["parse_mode"] == "empty"
    assert card["activities"] == []
    assert card["parse_errors"]


def test_unknown_text_preserves_raw_output() -> None:
    raw = "A future CLI format that is not recognized"
    result = parse_marketplace_output(raw)
    assert result["raw_data"] == raw
    assert result["parse_errors"]


def test_pack_json_output() -> None:
    packs = parse_pack_list_output(read("packs.json"))
    assert len(packs) == 2
    assert packs[0]["slug"] == "genesis"
    assert packs[0]["floor_price"] == 12.5


def test_official_marketplace_cli_shape() -> None:
    raw = '''{
      "collection": [
        {
          "tokenId": "123456789",
          "name": "Charizard",
          "setName": "Base Set",
          "cardNumber": "4/102",
          "pokemonName": "Charizard",
          "ownerAddress": "0xabc",
          "askPriceInUSDT": "125000000000000000000",
          "fmvPriceInUSD": "11999",
          "attributes": [],
          "vaultLocation": "platform",
          "gradingCompany": "PSA",
          "grade": "10",
          "year": 1999,
          "tier": "S",
          "owner": {"username": "collector"}
        }
      ],
      "pagination": {"total": 42, "limit": 10, "offset": 0, "hasMore": true}
    }'''
    result = parse_marketplace_output(raw)
    assert result["parse_errors"] == []
    assert len(result["cards"]) == 1
    card = result["cards"][0]
    assert card["token_id"] == "123456789"
    assert card["current_price"] == 125.0
    assert card["fmv_price"] == 119.99
    assert card["owner"] == "collector"
    assert card["is_listed"] is True
    assert result["summary"]["total_cards"] == 42.0


def test_official_marketplace_unlisted_uses_fmv() -> None:
    raw = '''{
      "collection": [{
        "tokenId": "7",
        "name": "Pikachu",
        "setName": "Promo",
        "askPriceInUSDT": "NO-ASK-PRICE",
        "fmvPriceInUSD": "2500",
        "gradingCompany": "PSA",
        "grade": "9",
        "year": 2020,
        "owner": null
      }],
      "pagination": {"total": 1, "limit": 10, "offset": 0, "hasMore": false}
    }'''
    result = parse_marketplace_output(raw)
    card = result["cards"][0]
    assert card["current_price"] == 25.0
    assert card["ask_price"] is None
    assert card["is_listed"] is False


def test_official_card_cli_shape() -> None:
    raw = '''{
      "collectible": {
        "tokenId": "123",
        "name": "Charizard",
        "setName": "Base Set",
        "cardNumber": "4/102",
        "pokemonName": "Charizard",
        "ownerAddress": "0xabc",
        "askPriceInUSDT": "125000000000000000000",
        "fmvPriceInUSD": "11999",
        "buybackBaseValueInUSD": "10000",
        "attributes": [],
        "vaultLocation": "platform",
        "gradingCompany": "PSA",
        "grade": "10",
        "year": 1999,
        "tier": "S",
        "type": "POKEMON",
        "owner": {"username": "collector"}
      },
      "pricing": {
        "price": {"value": "125000000000000000000", "token": "USDT"},
        "top_offer": {"value": "120000000000000000000", "token": "USDT"},
        "last_sale": {"value": "110000000000000000000", "token": "USDT"},
        "price_history": [
          {"timestamp": "2026-07-10T00:00:00Z", "amount": {"value": "100000000000000000000", "token": "USDT"}}
        ]
      },
      "activities": {
        "activities": [
          {
            "user": "0xseller",
            "timestamp": "1783728000",
            "blockNumber": "1",
            "txHash": "0xtx",
            "bidder": "0xbuyer",
            "asker": "0xseller",
            "nftTokenId": "123",
            "erc20Token": "0xusdt",
            "amount": "110000000000000000000",
            "feeAccrued": "0",
            "type": "sell"
          }
        ],
        "nextCursor": null
      }
    }'''
    result = parse_card_output(raw)
    assert result["parse_errors"] == []
    assert result["token_id"] == "123"
    assert result["current_price"] == 125.0
    assert result["top_offer"] == 120.0
    assert result["last_sale_price"] == 110.0
    assert len(result["activities"]) == 1
    assert len(result["price_history"]) == 2


def test_official_pack_cli_shapes() -> None:
    raw = '''{
      "cardPacks": [
        {
          "slug": "pokemon-base",
          "name": "Pokemon Base",
          "packType": "limited",
          "stage": "active",
          "description": null,
          "author": "Renaiss",
          "priceInUsdt": "50000000000000000000",
          "expectedValueInUsd": "6500",
          "featuredCardFmvInUsd": "12000"
        }
      ]
    }'''
    packs = parse_pack_list_output(raw)
    assert len(packs) == 1
    assert packs[0]["slug"] == "pokemon-base"
    assert packs[0]["pack_price"] == 50.0
    assert packs[0]["expected_value"] == 65.0
