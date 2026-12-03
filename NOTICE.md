# Upstream notice

This backport is based on More Radical Trainers: SV v1.1 by fyre520. The Modrinth project lists the work under the MIT License. The original archive is retained at `upstream/MoreRadicalTrainers1.1.zip`.

No upstream logo, texture, or model assets were included. The project icon was created specifically for this backport.

The port adds compatibility metadata for the 1.20.1 RCT/Cobblemon Trainers API. Missing gender values are assigned deterministically from the Cobblemon 1.5.2 species ratio, and missing natures use Hardy. Fields unsupported by the legacy API (per-trainer AI, battle rules, trainer bag, and battle format) are omitted from the release data pack.

