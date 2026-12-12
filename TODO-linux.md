# TODO: open checks before the next releases

Delete this file once everything below is done.

## Griffon's Bite

Install `griffons-bite/override/griffons-bite/` and test with a save that has no Griffon's Bite
yet. Already confirmed on Windows: Bodahn has it when you come to camp, the name and
description show, the tooltip lists all properties, any character can equip it, he asks
20 gold 10 copper, and he adds no second one while a companion has it equipped.

- A rogue with Lethality and Cunning above Strength: compare the damage on the character sheet
  with and without Griffon's Bite equipped (look at damage, not attack or crit: the item also
  gives +6 attack and +15% critical chance).
- Find out how much damage a point of Cunning gives under Lethality, before the docs promise
  more than "+4 Cunning". `combat_damage_h` computes
  `Combat_Damage_GetAttributeBonus(attacker, hand, weapon) * GetWeaponAttributeBonusFactor(weapon)`,
  but both functions are defined elsewhere, probably in `core_h`. Needs the toolset (Windows):
  open and save `griffons_bite_store` unchanged, which exports `core_h.nss` and the other
  headers to `packages\core\override\toolsetexport\`; read them, then empty that folder.
  Don't use Tools > Export All: it exports the whole module (about 15,700 resources, hours)
  into the module's override folder.

## Dual-Weapon talents for Arcane Warriors

The tables are rebuilt with the strings' closing NUL. Replace the installed 0.2.3 as the Nexus
page's "Updating from 0.2.3" says, then:

- An Arcane Warrior who learns the copied talents gets the originals on the next area load.

## Releases

Don't start a release before the branch is merged into `main`: the workflows there still expect
the deleted `nexus` environment.
