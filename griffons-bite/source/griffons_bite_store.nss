// -----------------------------------------------------------------------------
// griffons_bite_store
// -----------------------------------------------------------------------------
/*
    Runs when the party camp loads (prcscr_griffonsbite.gda, AreaListName
    cam100ar_camp_plains). Puts Griffon's Bite into Bodahn's stock, unless his
    store or the party already has it: sold back, it stays in the store; bought,
    it is not added again.
*/
// -----------------------------------------------------------------------------

#include "core_h"

const string GRB_ITEM_TAG = "griffons_bite";
const string GRB_STORE_TAG = "store_camp_bodahn";
const resource GRB_ITEM = R"griffons_bite.uti";

void main()
{
    object oStore = GetObjectByTag(GRB_STORE_TAG);
    if (!IsObjectValid(oStore))
        return;

    // CountItemsByTag, not GetItemPossessedBy: the toolset declares the latter, but the game
    // does not implement it ("cannot execute function")
    if (CountItemsByTag(oStore, GRB_ITEM_TAG) > 0)
        return;
    if (CountItemsByTag(GetHero(), GRB_ITEM_TAG) > 0)
        return;

    CreateItemOnObject(GRB_ITEM, oStore, 1, "", TRUE);
}
