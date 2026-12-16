# Upstream notice

This backport is based on More Radical Trainers: SV v1.8.1 by fyre520. The Modrinth project lists the work under the MIT License. The original v1.8.1 archive is retained at `upstream/MoreRadicalTrainers1.8.1.zip`; the v1.1 archive is retained as the reference for the project's established 24-trainer scope.

No upstream logo, texture, or model assets were included. The project icon was created specifically for this backport.

The port adds compatibility metadata for the 1.20.1 RCT/Cobblemon Trainers API. Missing gender values are assigned deterministically from the Cobblemon 1.5.2 species ratio, and missing natures use Hardy. Fields unsupported by the legacy API (per-trainer AI, battle rules, trainer bag, and battle format) are omitted from the release data pack. The current release substitutes Thunderbolt for unsupported Thunderclap, converts the Rotom `mow_form` aspect to `mow`, and maps badge-only advancement icons to vanilla items.

