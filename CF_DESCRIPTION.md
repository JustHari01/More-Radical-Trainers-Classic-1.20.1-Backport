This unofficial backport brings the v1.1 trainer data from More Radical Trainers: SV to Minecraft 1.20.1. It adds 24 Hoenn, Sinnoh, and Unova Gym Leader trainers with 144 Pokémon and 24 defeat advancements.

Requires Cobblemon 1.5.2 and Radical Cobblemon Trainers 0.12.1-beta for Minecraft 1.20.1. Install the ZIP as a world data pack.

The trainer teams retain their species, levels, abilities, moves, IVs, EVs, held items, and regional aspects. For values left unset in the upstream data, gender is selected deterministically from the species ratio and nature is set to Hardy, a neutral nature, so the legacy trainer API can load the teams.

The 1.20.1 trainer API does not support the newer per-trainer AI, bag, battle-rule, or battle-format fields. Those settings are omitted; battles use the behavior supplied by the installed legacy trainer mods. The original pack's v1.1 archive and MIT attribution are included in the source repository.

Upstream project by fyre520: https://modrinth.com/mod/more-radical-trainers
Port source: https://github.com/JustHari01/More-Radical-Trainers-Classic-1.20.1-Backport

AI assistance was used in preparing this unofficial backport.

