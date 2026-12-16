from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "release" / "MoreRadicalTrainers-ClassicLeaders-1.8.1-1.20.1-r2.zip"
UPSTREAM = ROOT / "upstream" / "MoreRadicalTrainers1.8.1.zip"
SCOPE = ROOT / "upstream" / "MoreRadicalTrainers1.1.zip"
ICON = ROOT / "src" / "pack.png"
EXPECTED_UNSUPPORTED = {"ai", "battleRules", "bag", "battleFormat"}
MOVE_COMPATIBILITY = {"thunderclap": "thunderbolt"}
ASPECT_COMPATIBILITY = {"mow_form": "mow"}
BADGE_ICON_COMPATIBILITY = {
    "knuckle_badge": "minecraft:iron_ingot", "heat_badge": "minecraft:blaze_powder",
    "mind_badge": "minecraft:amethyst_shard", "balance_badge": "minecraft:gold_ingot",
    "stone_badge": "minecraft:cobblestone", "rain_badge": "minecraft:water_bucket",
    "dynamo_badge": "minecraft:redstone", "feather_badge": "minecraft:feather",
    "mine_badge": "minecraft:iron_pickaxe", "icicle_badge": "minecraft:packed_ice",
    "fen_badge": "minecraft:lily_pad", "relic_badge": "minecraft:amethyst_shard",
    "forest_badge": "minecraft:oak_sapling", "cobble_badge": "minecraft:stone",
    "coal_badge": "minecraft:coal", "beacon_badge": "minecraft:beacon",
    "freeze_badge": "minecraft:blue_ice", "insect_badge": "minecraft:honeycomb",
    "basic_badge": "minecraft:map", "trio_badge": "minecraft:grass_block",
    "quake_badge": "minecraft:sand", "legend_badge": "minecraft:dragon_breath",
    "bolt_badge": "minecraft:lightning_rod", "cascade_badge": "minecraft:water_bucket",
    "soul_badge": "minecraft:ghast_tear", "jet_badge": "minecraft:elytra",
}


def load_json(archive: zipfile.ZipFile, name: str) -> dict:
    return json.loads(archive.read(name))


def main() -> None:
    assert ARCHIVE.is_file(), f"Missing release archive: {ARCHIVE}"
    assert UPSTREAM.is_file(), f"Missing latest upstream archive: {UPSTREAM}"
    assert SCOPE.is_file(), f"Missing established-scope archive: {SCOPE}"
    assert ICON.is_file(), f"Missing pack icon: {ICON}"

    with Image.open(ICON) as image:
        assert image.format == "PNG"
        assert image.size == (512, 512), f"Unexpected icon dimensions: {image.size}"

    with zipfile.ZipFile(ARCHIVE) as release, zipfile.ZipFile(UPSTREAM) as upstream, zipfile.ZipFile(SCOPE) as scope:
        names = release.namelist()
        assert len(names) == len(set(names)), "Release contains duplicate paths"
        assert "pack.mcmeta" in names and "pack.png" in names
        assert "src/pack.mcmeta" not in names and "MoreRadicalTrainers1.8.1/pack.mcmeta" not in names
        assert release.read("pack.png") == ICON.read_bytes(), "ZIP icon differs from reviewed source icon"

        meta = load_json(release, "pack.mcmeta")
        assert meta["pack"]["pack_format"] == 15, meta

        json_names = [name for name in names if name.endswith(".json")]
        parsed = {name: load_json(release, name) for name in json_names}
        trainer_prefix = "data/rctmod/trainers/"
        advancement_prefix = "data/rctmod/advancements/trainers/"
        trainer_names = sorted(name for name in parsed if name.startswith(trainer_prefix))
        advancement_names = sorted(name for name in parsed if name.startswith(advancement_prefix))
        assert len(trainer_names) == 24, len(trainer_names)
        assert len(advancement_names) == 24, len(advancement_names)
        assert not any(name.startswith("data/rctmod/advancement/") for name in names)

        scope_trainer_names = {
            Path(name).name
            for name in scope.namelist()
            if name.startswith(trainer_prefix)
            and name.endswith(".json")
            and name.count("/") == 3
        }
        upstream_trainers = {
            Path(name).name: load_json(upstream, name)
            for name in upstream.namelist()
            if name.startswith("data/rctmod/trainers/")
            and name.endswith(".json")
            and name.count("/") == 3
            and Path(name).name in scope_trainer_names
        }
        assert len(upstream_trainers) == 24, len(upstream_trainers)
        scope_advancement_names = {
            Path(name).name
            for name in scope.namelist()
            if name.startswith("data/rctmod/advancement/")
            and name.endswith(".json")
        }
        upstream_advancements = {
            Path(name).name: load_json(upstream, name)
            for name in upstream.namelist()
            if name.startswith("data/rctmod/advancement/")
            and name.endswith(".json")
            and Path(name).name in scope_advancement_names
        }
        assert len(upstream_advancements) == 24, len(upstream_advancements)

        pokemon_count = 0
        for name in trainer_names:
            trainer = parsed[name]
            source = upstream_trainers[Path(name).name]
            assert trainer.get("name") == source.get("name"), name
            assert trainer.get("displayName") == source.get("name"), name
            assert not (EXPECTED_UNSUPPORTED & trainer.keys()), name
            assert len(trainer["team"]) == len(source["team"]), name
            for slot, (pokemon, original) in enumerate(zip(trainer["team"], source["team"], strict=True), 1):
                required = {"species", "gender", "level", "nature", "ability", "moveset", "ivs", "evs"}
                assert required <= pokemon.keys(), (name, slot, required - pokemon.keys())
                assert pokemon["species"].split(":")[-1] == original["species"].split(":")[-1], (name, slot)
                assert pokemon["species"].startswith("cobblemon:"), (name, slot)
                for key in ("level", "ability", "moveset", "ivs", "evs", "heldItem", "aspects"):
                    if key in original:
                        expected = original[key]
                        actual = pokemon.get(key)
                        if key == "ability":
                            expected = str(expected).lower()
                        if key == "moveset":
                            expected = [MOVE_COMPATIBILITY.get(str(move).split(":")[-1].lower(), str(move).split(":")[-1].lower()) for move in expected]
                        if key == "heldItem":
                            expected = f"cobblemon:{expected}" if ":" not in str(expected) else expected
                        if key == "aspects":
                            expected = [ASPECT_COMPATIBILITY.get(str(aspect).lower(), str(aspect).lower()) for aspect in expected]
                        assert actual == expected, (name, slot, key, actual, expected)
                if "heldItem" in pokemon:
                    assert pokemon["heldItem"].startswith("cobblemon:"), (name, slot)
                assert pokemon["nature"].startswith("cobblemon:"), (name, slot)
                pokemon_count += 1

        assert pokemon_count == 144, pokemon_count
        for name in advancement_names:
            advancement = parsed[name]
            icon = advancement.get("display", {}).get("icon", {})
            assert "item" in icon and "id" not in icon, (name, icon)
            original = upstream_advancements[Path(name).name]
            original_icon = original.get("display", {}).get("icon", {})
            original_item = str(original_icon.get("item", original_icon.get("id", "")))
            if original_item.startswith("cobblemonpokemonbadges:"):
                expected_icon = BADGE_ICON_COMPATIBILITY[original_item.split(":", 1)[1]]
            else:
                expected_icon = original_item
            assert icon["item"] == expected_icon, (name, icon["item"], expected_icon)

    description = (ROOT / "CF_DESCRIPTION.md").read_text(encoding="utf-8").strip()
    assert description.endswith("AI assistance was used in preparing this unofficial backport."), "AI disclosure must be last in CF description"
    assert "https://github.com/JustHari01/More-Radical-Trainers-Classic-1.20.1-Backport" in description
    assert "https://modrinth.com/mod/more-radical-trainers" in description

    digest = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    print(json.dumps({
        "result": "PASS",
        "release_sha256": digest,
        "zip_entries": len(names),
        "trainers": 24,
        "pokemon": pokemon_count,
        "advancements": 24,
        "icon": "512x512 PNG",
        "ai_disclosure": "final line of CurseForge description",
    }, indent=2))


if __name__ == "__main__":
    main()
