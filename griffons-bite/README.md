# Griffon's Bite

Who said that Rogues must only use daggers or bows? One of the many features of Origins that was sadly dropped in the sequels is that all classes can use all weapon types. 
The Arcane Warrior is the obvious example, but the possibilities are only limited by attribute requirements.

This mod adds a copy of the [Griffon's Beak](https://dragonage.fandom.com/wiki/Griffon's_Beak) battleaxe, tailored for Rogues. It has no attribute requirements and bonuses suitable for an Assassin. Bodahn sells it in the party camp.

The weapon was inspired by A Kis Herceg's awesome
[two-handed assassin build](https://www.youtube.com/watch?v=71cv07YrfRQ). Check out
[his channel](https://www.youtube.com/@AKisHerceg), he has other off-the-beaten-path build
ideas that are a fun new way to play.

## What it changes

| | Griffon's Beak (game) | Griffon's Bite |
|---|---|---|
| Weapon | Battleaxe, two-handed | Battleaxe, two-handed |
| Requires | Strength | nothing (No attribute requirements) |
| Properties | +4 damage vs. darkspawn; Grey Warden only | No attribute requirements; +6 attack; +15% melee critical chance; +4 Cunning; +4 damage vs. darkspawn |
| Set | with Griffon's Helm (immune to flanking) | none |
| Cost (`Cost` field) | 1333 | 4556: 20 gold 10 copper at Bodahn |
| Material, tier, model, icon | | as Griffon's Beak |

- `griffons_bite.uti` is the item: a copy of `gen_im_wep_mel_bax_grf.uti` with every field.
  Only the resource name and tag (`griffons_bite`), the name and description, the cost, the
  properties and the set differ.
- The requirement goes through the game's own property "No attribute requirements"
  (`itemprps.gda` row 10000), which Everd's weapons in the Proving also have. The item stays
  a Battleaxe (base item 40), so talents that look at the weapon treat it as one: Lethality
  works on it as on any other battleaxe.
- The name and the description are stored in the item itself, not in a talk table: the game
  loads a talk table only under the name of the game, a DLC or an AddIn, and ignores a loose
  one in override with a name of its own.
- `prcscr_griffonsbite.gda` runs `griffons_bite_store` when the party camp loads. If neither
  Bodahn's store nor anyone in the party pool (the hero with the shared backpack, and every
  recruited companion, equipped items included) has an item tagged `griffons_bite`, the
  script puts one into the store. Sold back, it stays in the store; bought, it is not added
  again.

## Building

`scripts/build.py` builds the two files from the game's files, with nothing but Python 3
(tested with 3.14). The repository's shared `scripts/daofiles.py` reads and writes the game's
archives, tables, item templates and talk tables. From the repository's root:

    python griffons-bite/scripts/build.py "<game folder>" griffons-bite/override/griffons-bite

The script in `source/` is compiled with the Dragon Age toolset, module Single Player: saving
it compiles it into `Documents\BioWare\Dragon Age\modules\Single Player\override\toolsetexport\`
and into the same folder under the game's own `modules\single player\`. Move the `.ncs` from
there into `override/griffons-bite/`, and delete both copies, or the game loads them too. The
toolset also knows functions the game does not run, such as `GetItemPossessedBy`: the script
compiles, but stops in the game with "cannot execute function" (`runscript` in the console
shows it).

The built mod, `override/griffons-bite/`, is committed: neither the files nor the script can
be built without the game, so the release workflow only packages what is there.

## Compatibility

- Needs no other mod. It changes no item of the game and adds to Bodahn's camp store
  without replacing it.
- Uses PRCSCR row 316100.
