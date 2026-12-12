# TODO on Windows: compile the store script for Griffon's Bite

Delete this file in the same commit that adds the compiled script.

1. Get the branch: `git clone -b feat/griffons-bite https://github.com/DrHarib0/dao-mods.git`
   (or `git pull` in an existing clone). The repository uses SHA-256 commit ids, so it needs
   a recent Git for Windows.
2. In the toolset, create the script `griffons_bite_store`, paste in
   `griffons-bite/source/griffons_bite_store.nss` and save it: saving compiles it.
3. Move `griffons_bite_store.ncs` from
   `Documents\BioWare\Dragon Age\packages\core\override\toolsetexport\` into
   `griffons-bite/override/griffons-bite/`, then empty `toolsetexport` (the game would load the
   copy there too).
4. Test in game, with the mod installed:
   - Bodahn in camp has exactly one Griffon's Bite in stock, and none is added once you own it.
   - The tooltip shows: No attribute requirements, +6 attack, +15% melee critical chance,
     +4 Cunning, +4 damage vs. darkspawn.
   - A rogue with low Strength can equip it, and Lethality's Cunning damage applies.
   - Its price is 10 times that of Griffon's Beak, which has a `Cost` field of 1333 (Griffon's
     Bite: 13330) and sells for 25,995 copper (2 gold 59 silver 95 copper). Selling Griffon's
     Bite should fetch about 26 gold (259,950 copper); if it fetches more, the game prices the
     properties too. Buying it from Bodahn should cost about 10 times what Griffon's Beak
     costs to buy. Note both prices, so the README and the Nexus page can state them.
5. Commit the `.ncs`, delete this file in the same commit, and push, e.g.
   `build: compile the Bodahn store script for Griffon's Bite`.

The release check already requires a compiled `.ncs` for every script in `source/` that has a
`main()`, so `release.env` needs no change. Don't start a release before the branch is merged
into `main`: the workflows there still expect the deleted `nexus` environment.
