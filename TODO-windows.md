# TODO on Windows: in-game checks before the next releases

Delete this file once every check below has passed.

## Griffon's Bite

Install `griffons-bite/override/griffons-bite/` and test with a save that has no Griffon's Bite
yet. Already confirmed: Bodahn has it when you come to camp, the name and description show,
the tooltip lists all properties, any character can equip it, he asks 20 gold 10 copper, and
he adds no second one while a companion has it equipped.

- A rogue's Lethality turns its +4 Cunning into damage.

## Dual-Weapon talents for Arcane Warriors

The tables are rebuilt with the strings' closing NUL. Replace the installed 0.2.3 as the Nexus
page's "Updating from 0.2.3" says, then:

- An Arcane Warrior who learns the copied talents gets the originals on the next area load.

Don't start a release before the branch is merged into `main`: the workflows there still expect
the deleted `nexus` environment.
