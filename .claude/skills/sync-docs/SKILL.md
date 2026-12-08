---
name: sync-docs
description: Keep README.md and the Nexus mod page text (nexus/description.bbcode, nexus/summary.txt) in step. Use whenever a change touches what the mod does or needs (talents, IDs, requirements, scripts in source/, the tables, installation, compatibility), whenever either README.md or a file in nexus/ is edited, and before starting a release.
---

# Keep README.md and the Nexus page in step

Every release sends `nexus/summary.txt` and `nexus/description.bbcode` to the Nexus mod
page (`nexus-page.yml`, called last by `release.yml`). Whatever they say at that commit is
what players read, so they must already match the mod when the release starts.

The two documents have different readers:
- **README.md:** GitHub visitors and whoever builds the mod. It covers how the mod works,
  building and compatibility.
- **nexus/description.bbcode:** players. It covers what the mod does, the talents,
  installation, compatibility and a link to GitHub. It has no build steps.

## What goes where

| Fact | README.md | nexus/description.bbcode | nexus/summary.txt |
|---|---|---|---|
| One-line pitch | first paragraph | first paragraph | the whole file |
| Talent IDs, copied ability, prerequisite, level, Dexterity | "What it changes" table | "What it changes" table | – |
| How the originals are granted (area load, `runscript aw_dualweapon`) | "What it changes" | "What it changes" | – |
| Respec safety check | "What it changes" | add it when it matters to players | – |
| Installation | – | "Installation" | – |
| Compatibility (no other mod needed, Dain's Fixes, IDs 316000–316003, Character Respecialization) | "Compatibility" | add it when it matters to players | – |
| Building, committed build output | "Building" | – (GitHub link only) | – |

When a fact changes, change it in every column that has it, in the same commit. If one
side is deliberately left out (e.g. a build detail), say so in the commit message body.

## Checks before committing

- **Numbers agree:** IDs, levels and Dexterity values in both tables match each other and
  `CHANGES` in `scripts/build_gda.py`. The script is the source of truth.
- **Names agree:** talent names (Training, Finesse, Expert, Mastery) and the script name
  (`aw_dualweapon`) match `source/`.
- **Summary:** `nexus/summary.txt` is one line. Nexus collapses line breaks and runs of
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

After a release, the API's `GET /v3/games/dragonage/mods/7137` (no key needed) returns the
stored description, which shows what Nexus made of it.
