# Dual-Weapon talents for Arcane Warriors

A small Dragon Age: Origins mod: Arcane Warriors can learn the four Dual-Weapon talents
(Training, Finesse, Expert, Mastery) in their own talent tree, with spell points.

An Arcane Warrior with two weapons misses often and its off hand gets almost no attribute
damage; the warrior and rogue talents that fix this are out of a mage's reach. This mod adds
copies of them to the "Class: Arcane Warrior" tab.

## What it changes

| ID | Copy of | Requires | Level | Dexterity |
|---|---|---|---|---|
| 316000 | Dual-Weapon Training (6) | Arcane Warrior | – | 12 |
| 316001 | Dual-Weapon Finesse (8) | 316000 | – | 16 |
| 316002 | Dual-Weapon Expert (5) | 316001 | 9 | 20 (instead of 26) |
| 316003 | Dual-Weapon Mastery (3036) | 316002 | 12 | 24 (instead of 36) |

- `ABI_base_awdual.gda` adds the four talents, copied from the game's `abi_base.gda` with all
  columns; only ID, label, talent type (spell points), tab, prerequisite and, for Expert and
  Mastery, the Dexterity requirement differ.
- The game checks Training, Expert and Mastery by their original IDs (off-hand damage,
  bleeding, Mastery's effects). So whoever learned a copy also gets the original, on the next
  area load (`prcscr_awdual.gda` runs `aw_dualweapon_area`). Finesse works as a copy alone.
  The copies of Expert and Mastery carry no passive of their own, so the original's bonus
  counts once.
- A mage who is no longer an Arcane Warrior (after a respec that does not know this mod)
  loses the copies and gets their points back on the next area load; the originals go too.
- `runscript aw_dualweapon` in the developer console does both at once.

## Building

`build_gda.py` builds the two tables from the game's files, with nothing but Python 3
(tested with 3.14); `daofiles.py` reads the game's archives and tables, copied from
[dao-modman](https://github.com/DrHarib0/dao-modman):

    python build_gda.py "<game folder>" override/aw-dual-weapon

The scripts in `source/` are compiled with the Dragon Age toolset (module Core Game
Resources), `aw_dualweapon_h` first.

The built mod, `override/aw-dual-weapon/`, is committed: neither the tables nor the scripts
can be built without the game, so the release workflow only packages what is there.

## Releasing

1. After changing `build_gda.py`: run it again (command above).
2. After changing anything in `source/`: compile again in the toolset, `aw_dualweapon_h`
   first, then every script that includes it, even if only the header changed. Move the new
   `.ncs` files from `Documents\BioWare\Dragon Age\packages\core\override\toolsetexport\`
   into `override/aw-dual-weapon/` and empty `toolsetexport`, so the game does not load the
   scripts twice.
3. Test in game, then commit sources and built files together.
4. Tag with the notes as the message, and push the tag:

       git tag -a v1.1 -m "What changed"
       git push origin main v1.1

The workflow (`.github/workflows/release.yml`) checks that the tables and a compiled script
for every `source/*.nss` with a `main()` are there; it cannot tell whether a `.ncs` is older
than its source, hence step 2. It zips the folder, creates the GitHub release, and uploads the
zip to Nexus once set up: the mod page and a first file uploaded by hand, then in the
repository settings an environment `nexus` with the secret `NEXUSMODS_API_KEY`, and the
variables `NEXUS_MOD_ID` and `NEXUS_FILE_ID`.

## Compatibility

- Uses IDs 316000–316003; no other ability table in the author's setup uses 316000–316999.
- Character Respecialization (weriK) does not know the copies: without a patch it leaves
  them learned and gives no points back for them. The area check above takes them away again
  if the character does not pick Arcane Warrior anew.
