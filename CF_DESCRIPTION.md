This unofficial backport updates the existing 24 Hoenn, Sinnoh, and Unova Gym Leader trainers from More Radical Trainers: SV v1.1 data to v1.8.1. It contains 24 trainers, 144 Pokémon, and 24 defeat advancements; other trainer series from the full upstream datapack are not included.

Requires Minecraft 1.20.1, Cobblemon 1.5.2, and Radical Cobblemon Trainers 0.12.1-beta with its matching Cobblemon Trainers API 1.1.11. Install the ZIP as a world data pack.

The trainer teams retain their species, levels, abilities, moves, IVs, EVs, held items, and regional aspects where supported by the legacy data. Four trainer records changed in upstream v1.8.1. For compatibility, Thunderclap is replaced with Thunderbolt, Rotom uses the legacy `mow` aspect ID, and badge advancement icons use vanilla items. The older trainer API does not support per-trainer AI, bag, battle-rule, or battle-format settings, so those fields are omitted. Unset gender is selected deterministically from Cobblemon 1.5.2 species ratios, and unset nature uses neutral Hardy.

The release has passed static checks but has not yet been tested in a live Minecraft runtime; this file is Alpha.

Upstream project by fyre520, licensed MIT: https://modrinth.com/mod/more-radical-trainers
Port source: https://github.com/JustHari01/More-Radical-Trainers-Classic-1.20.1-Backport

AI assistance was used in preparing this unofficial backport.
