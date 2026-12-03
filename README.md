# More Radical Trainers: Classic Leaders (UNOFFICIAL)

A Minecraft 1.20.1 backport of the v1.1 trainer data from **More Radical Trainers: SV** by fyre520. This release adds 24 Hoenn, Sinnoh, and Unova Gym Leader trainers with 144 Pokémon and their 24 defeat advancements.

## Requirements

- Minecraft 1.20.1
- Cobblemon 1.5.2
- Radical Cobblemon Trainers 0.12.1-beta
- Cobblemon Trainers API 1.1.11, supplied by the matching RCT release

Install the ZIP as a world data pack. The pack contains no mod JAR and no original texture or model assets.

## Compatibility details

The trainer teams keep their species, levels, abilities, moves, IVs, EVs, held items, and regional aspects. Species, item, and nature IDs are namespaced for the legacy 1.20.1 API; RCT's display-name field is supplied alongside the upstream name.

The older trainer API requires gender and nature values. Where v1.1 leaves them unset, this backport deterministically chooses gender using the species ratio in Cobblemon 1.5.2 and sets the neutral Hardy nature. Explicit upstream values are preserved.

The 1.20.1 trainer API does not read the newer per-trainer AI, battle rules, bag, or battle-format fields. Those settings are omitted; battles use the behavior provided by the installed 1.20.1 trainer mods.

## Test status

The release passes static checks for its archive layout, JSON data, trainer counts, advancement schema, preserved team fields, and icon dimensions. It has not yet been verified in a live Minecraft 1.20.1 runtime and is submitted to CurseForge as an Alpha file.

## Attribution and license

Upstream: [More Radical Trainers: SV](https://modrinth.com/mod/more-radical-trainers), v1.1 by fyre520, listed as MIT. The original v1.1 archive is included in `upstream/`; this port retains attribution and is released under MIT.

Port source: [JustHari01/More-Radical-Trainers-Classic-1.20.1-Backport](https://github.com/JustHari01/More-Radical-Trainers-Classic-1.20.1-Backport).

The project icon is original geometric artwork made for this backport. The source data pack contains no upstream icon, textures, or models.

## Rebuild

Run:

```powershell
python tools/create_icon.py
python tools/port_datapack.py
```

The conversion script downloads the upstream v1.1 ZIP and Cobblemon 1.5.2 for species compatibility data. It writes the ready-to-install pack to `release/` and records source hashes and conversion counts in `build-manifest.json`. Release output and downloaded mod JARs are not committed to the source repository.

AI assistance was used in preparing this unofficial backport.

