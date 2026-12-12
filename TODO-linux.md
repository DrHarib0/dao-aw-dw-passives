# TODO: open checks before the next releases

Delete this file once everything below is done.

## Griffon's Bite

Install `griffons-bite/override/griffons-bite/` and test with a save that has no Griffon's Bite
yet. Already confirmed on Windows: Bodahn has it when you come to camp, the name and
description show, the tooltip lists all properties, any character can equip it, he asks
20 gold 10 copper, and he adds no second one while a companion has it equipped.

- A rogue with Lethality and Cunning above Strength: the character sheet's damage should rise
  by about 2.5 with Griffon's Bite's +4 Cunning, compared with the same weapon without it
  (look at damage, not attack or crit). From `core_h`'s `Combat_Damage_GetAttributeBonus`:
  Lethality swaps Strength for Cunning when Cunning is higher; the bonus is (attribute - 10)
  times 50-75% for a two-handed main hand (the sheet shows 62.5%), times the weapon's
  attribute factor (1.0 for battleaxes); battleaxes use Strength alone (`itemstats.gda`).

## Dual-Weapon talents for Arcane Warriors

The tables are rebuilt with the strings' closing NUL. Replace the installed 0.2.3 as the Nexus
page's "Updating from 0.2.3" says, then:

- An Arcane Warrior who learns the copied talents gets the originals on the next area load.

## Releases

Don't start a release before the branch is merged into `main`: the workflows there still expect
the deleted `nexus` environment.
