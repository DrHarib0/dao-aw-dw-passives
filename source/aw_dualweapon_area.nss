// -----------------------------------------------------------------------------
// aw_dualweapon_area
// -----------------------------------------------------------------------------
/*
    Runs whenever an area loads (prcscr_awdual.gda, AreaListName "any"). For each
    party member: a mage who is no longer an Arcane Warrior loses the copies and
    gets their points back; everyone else who learned a copy gets its original.
*/
// -----------------------------------------------------------------------------

#include "aw_dualweapon_h"

void main()
{
    object[] arParty = GetPartyList();
    int nSize = GetArraySize(arParty);
    int i;

    for (i = 0; i < nSize; i++)
        AW_UpdateCreature(arParty[i]);
}
