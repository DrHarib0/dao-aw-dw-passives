# Griffons Bite

A small Dragon Age: Origins mod: Griffons Bite, a copy of the battleaxe Griffon's Beak for
rogues. It has no attribute requirements and has properties for rogues. Bodahn sells it in
the party camp.

The weapon was inspired by A Kis Herceg's awesome
[two-handed assassin build](https://www.youtube.com/watch?v=71cv07YrfRQ). Check out
[his channel](https://www.youtube.com/@AKisHerceg), he has other off-the-beaten-path build
ideas that are a fun new way to play.

## What it changes

| | Griffon's Beak (game) | Griffons Bite |
|---|---|---|
| Weapon | Battleaxe, two-handed | Battleaxe, two-handed |
| Requires | Strength | nothing (No attribute requirements) |
| Properties | extra damage vs. darkspawn; Grey Warden only | No attribute requirements; +2 Dexterity; +3% melee critical chance; +1 armor penetration |
| Set | with Griffon's Helm (immune to flanking) | none |
| Material, tier, cost, model, icon | | as Griffon's Beak |

- `griffons_bite.uti` is the item: a copy of `gen_im_wep_mel_bax_grf.uti` with every field.
  Only the resource name and tag (`griffons_bite`), the name and description, the properties
  and the set differ.
- The requirement goes through the game's own property "No attribute requirements"
  (`itemprps.gda` row 10000), which Everd's weapons in the Proving also have. The item stays
  a Battleaxe (base item 40), so talents that look at the weapon treat it as one: Lethality
  works on it as on any other battleaxe.
- `griffonsbite_en-us.tlk` holds the name and the description: string IDs 316100000 and
  316100001.
- `prcscr_griffonsbite.gda` runs `griffons_bite_store` when the party camp loads. If neither
  Bodahn's store nor the party has an item tagged `griffons_bite`, the script puts one into
  the store. Sold back, it stays in the store; bought, it is not added again.

## Building

`scripts/build.py` builds the three files from the game's files, with nothing but Python 3
(tested with 3.14). The repository's shared `scripts/daofiles.py` reads and writes the game's
archives, tables, item templates and talk tables. From the repository's root:

    python griffons-bite/scripts/build.py "<game folder>" griffons-bite/override/griffons-bite

The script in `source/` is compiled with the Dragon Age toolset (module Core Game Resources).

The built mod, `override/griffons-bite/`, is committed: neither the files nor the script can
be built without the game, so the release workflow only packages what is there.

## Compatibility

- Needs no other mod. It changes no item of the game and adds to Bodahn's camp store
  without replacing it.
- Uses PRCSCR row 316100 and string IDs 316100000–316100001.
