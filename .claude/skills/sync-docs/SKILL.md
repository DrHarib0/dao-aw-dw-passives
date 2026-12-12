---
name: sync-docs
description: Keep each mod's README.md and its Nexus mod page text (<mod>/nexus/description.bbcode, <mod>/nexus/summary.txt) in step, and the root README.md's list of mods. Use whenever a change touches what a mod does or needs (talents, items, IDs, requirements, scripts in source/, the built files, installation, compatibility), whenever a README.md or a file in a nexus/ folder is edited, when a mod is added, and before starting a release.
---

# Keep each mod's README.md and its Nexus page in step

The repository holds several mods, one folder each (`aw-dw-passives/`, `griffons-bite/`).
Every release of a mod sends `<mod>/nexus/summary.txt` and `<mod>/nexus/description.bbcode`
to that mod's Nexus page (`nexus-page.yml`, called last by `release.yml`). Whatever they say
at that commit is what players read, so they must already match the mod when the release
starts.

The documents have different readers:
- **<mod>/README.md:** GitHub visitors and whoever builds the mod. It covers how the mod
  works, building and compatibility.
- **<mod>/nexus/description.bbcode:** players. It covers what the mod does, installation,
  compatibility and a link to the mod's folder on GitHub. It has no build steps.
- **README.md at the root:** lists the mods with a one-line pitch each, and the shared
  tooling. When a mod is added, or its pitch changes, update its row.

## What goes where: aw-dw-passives

Paths are inside `aw-dw-passives/`.

| Fact | README.md | nexus/description.bbcode | nexus/summary.txt |
|---|---|---|---|
| One-line pitch | first paragraph | first paragraph | the whole file |
| Talent IDs, copied ability, prerequisite, level, Dexterity | "What it changes" table | "What it changes" table | – |
| How the originals are granted (area load, `runscript aw_dualweapon`) | "What it changes" | "What it changes" | – |
| Respec safety check | "What it changes" | add it when it matters to players | – |
| Installation: extract into packages/core/override, the zip's folder (named like the mod's folder) | – | "Installation" | – |
| Compatibility (no other mod needed, Dain's Fixes, IDs 316000–316003, Character Respecialization) | "Compatibility" | add it when it matters to players | – |
| Building, committed build output | "Building" | – (GitHub link only) | – |

## What goes where: griffons-bite

Paths are inside `griffons-bite/`.

| Fact | README.md | nexus/description.bbcode | nexus/summary.txt |
|---|---|---|---|
| Intro: every class can use every weapon, only attribute requirements limit it | first paragraph | first paragraph | – |
| Pitch: a copy of Griffon's Beak for Rogues, wiki link, Bodahn | second paragraph | second paragraph | the whole file |
| Inspiration: credit to A Kis Herceg, links to the build video and his channel | third paragraph | third paragraph | – |
| Requirement, properties, set, compared with Griffon's Beak | "What it changes" table | "What it changes" table | no attribute requirements, properties briefly |
| Bodahn sells it, not added twice (`griffons_bite_store`) | "What it changes" | "What it changes" | Bodahn |
| Stays a battleaxe (property 10000, not a new base item): Lethality works | "What it changes" | "What it changes" | – |
| PRCSCR row 316100 | "What it changes", "Compatibility" | – | – |
| Cost and Bodahn's price | "What it changes" table | "What it changes" | – |
| Name and description stored in the item, not in a talk table | "What it changes" | – | – |
| Installation: extract into packages/core/override, the zip's folder (named like the mod's folder) | – | "Installation" | – |
| Building, committed build output | "Building" | – (GitHub link only) | – |

When a fact changes, change it in every column that has it, in the same commit. If one
side is deliberately left out (e.g. a build detail), say so in the commit message body.

## Checks before committing

- **Numbers agree (aw-dw-passives):** IDs, levels and Dexterity values in both tables match
  each other and `CHANGES` in `aw-dw-passives/scripts/build_gda.py`. The script is the
  source of truth.
- **Names agree (aw-dw-passives):** talent names (Training, Finesse, Expert, Mastery) and the
  script name (`aw_dualweapon`) match `aw-dw-passives/source/`.
- **Numbers agree (griffons-bite):** properties and their values, the cost, the PRCSCR ID,
  the name and the store tag match `griffons-bite/scripts/build.py`
  (`PROPERTIES`, `ITEM_CHANGES`, `PRCSCR_ID`, `NAME`, `PRCSCR_ROW`) and
  `griffons-bite/source/griffons_bite_store.nss`.
- **Summary:** `<mod>/nexus/summary.txt` is one line. Nexus collapses line breaks and runs of
  spaces, and it must not be blank.

## BBCode rules for nexus/description.bbcode

Nexus stores the text as BBCode, and the API turns every line break into `<br />`, exactly as
the page editor does. So:
- No Markdown (`**`, `#`, backticks, `[text](url)`). Use `[b]`, `[size=N]`, `[heading]`,
  `[url=…]…[/url]`, `[list][*]…[/list]`.
- Headings: `[heading]Title[/heading]` on its own line, with no blank line before or after
  it.
- Paragraphs are separated by one blank line. Within a paragraph, keep the text on one line.
- Tables: one row per line, `[tr][th]…[/th]…[/tr]` / `[tr][td]…[/td]…[/tr]`, between
  `[table]` and `[/table]` lines.
- Every opening tag needs its closing tag. Check the counts after editing.
- No `<br />` or other HTML in the file: Nexus adds the `<br />` itself.

After a release, the API's `GET /v3/games/dragonage/mods/<id>` (no key needed; 7137 is
aw-dw-passives, the id of griffons-bite is NEXUS_MOD_ID in its environment) returns the
stored description, which shows what Nexus made of it.
