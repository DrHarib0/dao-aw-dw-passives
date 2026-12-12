# Dragon Age: Origins mods

Small mods for Dragon Age: Origins, one folder each:

| Folder | Mod |
|---|---|
| [aw-dw-passives](aw-dw-passives/) | Dual-Weapon talents for Arcane Warriors: Arcane Warriors can learn the four Dual-Weapon talents in their own talent tree, with spell points. |
| [griffons-bite](griffons-bite/) | Griffon's Bite: a copy of the battleaxe Griffon's Beak for rogues, without attribute requirements. Bodahn sells it. |

Each folder has its own README (what the mod changes, building, compatibility), its Nexus page
text in `nexus/`, its build script in `scripts/`, its toolset scripts in `source/` and the
built mod, committed, in `override/`.

Shared by all mods:

- `scripts/daofiles.py` reads and writes the game's files: ERF archives, 2DA tables, item
  templates (GFF V3.2) and talk tables. Python 3 only.
- `scripts/changelog.py --mod <folder>` writes release notes from the conventional commits
  that touch a mod's folder.
- `.github/workflows/release.yml` releases one mod (input `mod`) on GitHub and Nexus;
  `<mod>/release.env` holds what differs between the mods. Tags are `<folder>/v<version>`.
