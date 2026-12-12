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

// Whether oCreature carries the item, in the backpack or equipped
int GRB_Carries(object oCreature)
{
    object[] aItems = GetItemsInInventory(oCreature, GET_ITEMS_OPTION_ALL, 0, GRB_ITEM_TAG);
    return GetArraySize(aItems) > 0;
}

void main()
{
    object oStore = GetObjectByTag(GRB_STORE_TAG);
    if (!IsObjectValid(oStore))
        return;

    // CountItemsByTag, not GetItemPossessedBy: the toolset declares the latter, but the game
    // does not implement it ("cannot execute function")
    if (CountItemsByTag(oStore, GRB_ITEM_TAG) > 0)
        return;

    // The hero holds the shared backpack; a companion may have it equipped. The party pool
    // holds every recruited companion, also those waiting in camp.
    if (GRB_Carries(GetHero()))
        return;
    object[] aParty = GetPartyPoolList();
    int nSize = GetArraySize(aParty);
    int i;
    for (i = 0; i < nSize; i++)
    {
        if (GRB_Carries(aParty[i]))
            return;
    }

    CreateItemOnObject(GRB_ITEM, oStore, 1, "", TRUE);
}
