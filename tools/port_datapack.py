from __future__ import annotations

import hashlib
import io
import json
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SOURCE_URL = "https://cdn.modrinth.com/data/kXl4B00S/versions/XrPHePfS/MoreRadicalTrainers1.8.1.zip"
COBBLEMON_URL = "https://cdn.modrinth.com/data/MdwFAVRL/versions/EVozVxCq/Cobblemon-fabric-1.5.2%2B1.20.1.jar"
SOURCE_ARCHIVE = ROOT / "upstream" / "MoreRadicalTrainers1.8.1.zip"
SCOPE_ARCHIVE = ROOT / "upstream" / "MoreRadicalTrainers1.1.zip"
SOURCE_VERSION = "1.8.1"
MOD_ID = "rctmod"
NEUTRAL_NATURE = "hardy"
UNSUPPORTED_OLD_API_FIELDS = ("ai", "battleRules", "bag", "battleFormat")
MOVE_COMPATIBILITY = {"thunderclap": "thunderbolt"}
ASPECT_COMPATIBILITY = {"mow_form": "mow"}
BADGE_ICON_COMPATIBILITY = {
    "knuckle_badge": "minecraft:iron_ingot",
    "heat_badge": "minecraft:blaze_powder",
    "mind_badge": "minecraft:amethyst_shard",
    "balance_badge": "minecraft:gold_ingot",
    "stone_badge": "minecraft:cobblestone",
    "rain_badge": "minecraft:water_bucket",
    "dynamo_badge": "minecraft:redstone",
    "feather_badge": "minecraft:feather",
    "mine_badge": "minecraft:iron_pickaxe",
    "icicle_badge": "minecraft:packed_ice",
    "fen_badge": "minecraft:lily_pad",
    "relic_badge": "minecraft:amethyst_shard",
    "forest_badge": "minecraft:oak_sapling",
    "cobble_badge": "minecraft:stone",
    "coal_badge": "minecraft:coal",
    "beacon_badge": "minecraft:beacon",
    "freeze_badge": "minecraft:blue_ice",
    "insect_badge": "minecraft:honeycomb",
    "basic_badge": "minecraft:map",
    "trio_badge": "minecraft:grass_block",
    "quake_badge": "minecraft:sand",
    "legend_badge": "minecraft:dragon_breath",
    "bolt_badge": "minecraft:lightning_rod",
    "cascade_badge": "minecraft:water_bucket",
    "soul_badge": "minecraft:ghast_tear",
    "jet_badge": "minecraft:elytra",
}

def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "MoreRadicalTrainers-Backport/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def load_source_bytes() -> bytes:
    SOURCE_ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
    if SOURCE_ARCHIVE.exists():
        return SOURCE_ARCHIVE.read_bytes()
    data = download(SOURCE_URL)
    SOURCE_ARCHIVE.write_bytes(data)
    return data

def namespace(value: str, default: str = "cobblemon") -> str:
    value = str(value).strip()
    return value if ":" in value else f"{default}:{value}"

def gender_for(male_ratio: float, trainer_id: str, slot: int, species: str) -> str:
    if male_ratio < 0:
        return "NONE"
    if male_ratio <= 0:
        return "FEMALE"
    if male_ratio >= 1:
        return "MALE"
    seed_text = f"{trainer_id}:{slot}:{species}".encode("utf-8")
    seed = int.from_bytes(hashlib.sha256(seed_text).digest()[:8], "big")
    return "MALE" if seed / 2**64 < male_ratio else "FEMALE"

def load_species_catalog(jar_data: bytes) -> tuple[dict[str, dict], dict[str, float], dict[str, str]]:
    catalog: dict[str, dict] = {}
    ratios: dict[str, float] = {}
    with zipfile.ZipFile(io.BytesIO(jar_data)) as jar:
        for entry in jar.infolist():
            name = entry.filename
            if not name.startswith("data/cobblemon/species/") or not name.endswith(".json"):
                continue
            slug = PurePosixPath(name).stem.lower()
            record = json.loads(jar.read(entry))
            catalog[slug] = record
            if "maleRatio" in record:
                ratios[slug] = float(record["maleRatio"])
        locale = json.loads(jar.read("assets/cobblemon/lang/en_us.json"))
    return catalog, ratios, locale

def selected_scope_names(scope_data: bytes, prefix: str) -> set[str]:
    with zipfile.ZipFile(io.BytesIO(scope_data)) as archive:
        return {
            PurePosixPath(entry.filename).name
            for entry in archive.infolist()
            if entry.filename.startswith(prefix) and entry.filename.endswith(".json")
        }

def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

def species_ability_ids(record: dict) -> set[str]:
    values = list(record.get("abilities", []))
    for form in record.get("forms", []) or []:
        values.extend(form.get("abilities", []))
    return {str(value).lower().removeprefix("h:") for value in values if isinstance(value, str)}

def species_aspect_ids(record: dict) -> set[str]:
    values = list(record.get("aspects", []))
    for form in record.get("forms", []) or []:
        values.extend(form.get("aspects", []))
    return {str(value).lower() for value in values if isinstance(value, str)}

def convert() -> None:
    source_data = load_source_bytes()
    scope_data = SCOPE_ARCHIVE.read_bytes()
    cobblemon_data = download(COBBLEMON_URL)
    catalog, ratios, locale = load_species_catalog(cobblemon_data)
    src = zipfile.ZipFile(io.BytesIO(source_data))
    target_trainer_names = selected_scope_names(scope_data, f"data/{MOD_ID}/trainers/")
    target_advancement_names = selected_scope_names(scope_data, f"data/{MOD_ID}/advancement/")

    team_paths = sorted(
        entry.filename for entry in src.infolist()
        if entry.filename.startswith(f"data/{MOD_ID}/trainers/")
        and entry.filename.endswith(".json")
        and len(PurePosixPath(entry.filename).parts) == 4
        and PurePosixPath(entry.filename).name in target_trainer_names
    )
    if len(team_paths) != 24:
        raise RuntimeError(f"Expected the 24 established Classic Leaders trainer IDs in upstream {SOURCE_VERSION}, found {len(team_paths)}")

    out = ROOT / "src"
    for old in out.rglob("*.json"):
        old.unlink()

    total_pokemon = 0
    inferred_gender = 0
    inferred_nature = 0
    species_used: set[str] = set()
    items_used: set[str] = set()
    moves_used: set[str] = set()
    trainer_ids: set[str] = set()

    for entry_name in team_paths:
        entry = PurePosixPath(entry_name)
        trainer_id = entry.stem
        if trainer_id in trainer_ids:
            raise RuntimeError(f"Duplicate trainer id: {trainer_id}")
        trainer_ids.add(trainer_id)

        data = json.loads(src.read(entry_name))
        display_name = data.get("name")
        if not display_name:
            raise RuntimeError(f"Missing trainer name in {entry_name}")
        data["displayName"] = display_name

        # These settings belong to newer trainer API versions and are ignored by
        # the official RCT/Cobblemon Trainers API supported on Minecraft 1.20.1.
        for field in UNSUPPORTED_OLD_API_FIELDS:
            data.pop(field, None)

        converted_team = []
        for slot, pokemon in enumerate(data.get("team", [])):
            original_species = str(pokemon["species"]).split(":")[-1].lower()
            if original_species not in catalog:
                raise RuntimeError(f"Species absent from Cobblemon 1.5.2: {original_species}")
            pokemon["species"] = namespace(pokemon["species"])
            pokemon["ability"] = str(pokemon["ability"]).lower()
            if pokemon["ability"] not in species_ability_ids(catalog[original_species]):
                raise RuntimeError(f"Ability {pokemon['ability']} is not supported for {original_species} in Cobblemon 1.5.2")

            converted_moves = []
            for move in pokemon.get("moveset", []):
                move_id = str(move).split(":")[-1].lower()
                converted_move = MOVE_COMPATIBILITY.get(move_id, move_id)
                if f"cobblemon.move.{converted_move}" not in locale:
                    raise RuntimeError(f"Move {move_id} has no Cobblemon 1.5.2 move entry")
                converted_moves.append(converted_move)
            pokemon["moveset"] = converted_moves

            if not pokemon.get("gender"):
                if original_species not in ratios:
                    raise RuntimeError(f"No species gender ratio for {original_species}")
                pokemon["gender"] = gender_for(ratios[original_species], trainer_id, slot, original_species)
                inferred_gender += 1
            else:
                pokemon["gender"] = str(pokemon["gender"]).upper()

            if not pokemon.get("nature"):
                pokemon["nature"] = NEUTRAL_NATURE
                inferred_nature += 1
            pokemon["nature"] = namespace(str(pokemon["nature"]).lower())

            if pokemon.get("heldItem"):
                pokemon["heldItem"] = namespace(pokemon["heldItem"])
                items_used.add(pokemon["heldItem"].split(":", 1)[1])

            if pokemon.get("aspects") is not None:
                if not isinstance(pokemon["aspects"], list):
                    raise RuntimeError(f"Expected aspects array in {trainer_id} slot {slot + 1}")
                pokemon["aspects"] = [ASPECT_COMPATIBILITY.get(str(aspect).lower(), str(aspect).lower()) for aspect in pokemon["aspects"]]
                unknown_aspects = set(pokemon["aspects"]) - species_aspect_ids(catalog[original_species])
                if unknown_aspects:
                    raise RuntimeError(f"Unknown Cobblemon aspects for {original_species}: {sorted(unknown_aspects)}")

            required = {"species", "gender", "level", "nature", "ability", "moveset", "ivs", "evs"}
            missing = required.difference(pokemon)
            if missing:
                raise RuntimeError(f"{trainer_id} slot {slot + 1} lacks {sorted(missing)}")

            species_used.add(original_species)
            moves_used.update(str(move).lower() for move in pokemon["moveset"])
            converted_team.append(pokemon)
            total_pokemon += 1

        data["team"] = converted_team
        write_json(out / entry_name, data)

    advancement_paths = sorted(
        entry.filename for entry in src.infolist()
        if entry.filename.startswith(f"data/{MOD_ID}/advancement/")
        and entry.filename.endswith(".json")
        and PurePosixPath(entry.filename).name in target_advancement_names
    )
    if len(advancement_paths) != 24:
        raise RuntimeError(f"Expected the 24 established Classic Leaders advancements in upstream {SOURCE_VERSION}, found {len(advancement_paths)}")

    for entry_name in advancement_paths:
        entry = PurePosixPath(entry_name)
        out_name = PurePosixPath("data", MOD_ID, "advancements", *entry.parts[3:])
        data = json.loads(src.read(entry_name))
        icon = data.get("display", {}).get("icon", {})
        if "id" in icon and "item" not in icon:
            icon["item"] = icon.pop("id")
        if "item" not in icon:
            raise RuntimeError(f"Advancement icon missing 1.20.1 item field in {entry_name}")
        icon_item = str(icon["item"])
        if icon_item.startswith("cobblemonpokemonbadges:"):
            badge_id = icon_item.split(":", 1)[1]
            if badge_id not in BADGE_ICON_COMPATIBILITY:
                raise RuntimeError(f"No legacy advancement icon mapping for {icon_item}")
            icon["item"] = BADGE_ICON_COMPATIBILITY[badge_id]
        write_json(out / out_name, data)

    if total_pokemon != 144:
        raise RuntimeError(f"Expected 144 Pokémon, found {total_pokemon}")

    missing_item_translations = sorted(
        item for item in items_used
        if f"item.cobblemon.{item}" not in locale
    )
    if missing_item_translations:
        raise RuntimeError(f"Unknown Cobblemon held items: {missing_item_translations}")

    known_natures = {
        key.removeprefix("cobblemon.nature.")
        for key in locale
        if key.startswith("cobblemon.nature.") and not key.endswith(".desc")
    }
    final_natures = set()
    for name in team_paths:
        raw = json.loads(src.read(name))
        for pokemon in raw.get("team", []):
            final_natures.add(str(pokemon.get("nature") or NEUTRAL_NATURE).split(":")[-1].lower())
    unknown_natures = sorted(final_natures - known_natures)
    if unknown_natures:
        raise RuntimeError(f"Unknown Cobblemon nature IDs: {unknown_natures}")

    pack_meta = {
        "pack": {
            "pack_format": 15,
            "description": "More Radical Trainers: Classic Leaders (UNOFFICIAL) for Minecraft 1.20.1"
        }
    }
    write_json(out / "pack.mcmeta", pack_meta)
    if not (out / "pack.png").exists():
        raise RuntimeError("Run tools/create_icon.py before building the pack")

    manifest = {
        "upstream": {
            "project": "More Radical Trainers: SV",
            "author": "fyre520",
            "version": SOURCE_VERSION,
            "license": "MIT",
            "source_page": "https://modrinth.com/mod/more-radical-trainers",
            "archive_sha256": sha256(source_data)
        },
        "scope_reference": {
            "project": "More Radical Trainers: SV",
            "author": "fyre520",
            "version": "1.1",
            "archive_sha256": sha256(scope_data),
            "purpose": "Preserves the existing 24-trainer Classic Leaders project scope"
        },
        "target": {
            "minecraft": "1.20.1",
            "cobblemon": "1.5.2",
            "radical_cobblemon_trainers": "0.12.1-beta"
        },
        "compatibility_conversion": {
            "namespaced_species_nature_and_items": True,
            "displayName_alias_for_legacy_RCT": True,
            "regional_aspects_preserved": True,
            "move_substitutions": MOVE_COMPATIBILITY,
            "aspect_substitutions": ASPECT_COMPATIBILITY,
            "badge_advancement_icon_substitutions": BADGE_ICON_COMPATIBILITY,
            "missing_gender": "deterministically selected from Cobblemon 1.5.2 maleRatio",
            "missing_nature": "cobblemon:hardy, a neutral nature",
            "removed_unsupported_fields": list(UNSUPPORTED_OLD_API_FIELDS),
            "cobblemon_jar_sha256": sha256(cobblemon_data)
        },
        "content": {
            "trainers": len(trainer_ids),
            "pokemon": total_pokemon,
            "advancements": len(advancement_paths),
            "species": len(species_used),
            "held_items": len(items_used),
            "unique_moves": len(moves_used),
            "inferred_gender_values": inferred_gender,
            "inferred_nature_values": inferred_nature
        }
    }
    write_json(ROOT / "build-manifest.json", manifest)

    release = ROOT / "release" / "MoreRadicalTrainers-ClassicLeaders-1.8.1-1.20.1-r2.zip"
    release.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(release, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(out.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(out).as_posix())

    print(json.dumps(manifest, indent=2))
    print(f"Release: {release}")
    print(f"Release SHA256: {sha256(release.read_bytes())}")

if __name__ == "__main__":
    convert()

