// -----------------------------------------------------------------------------
// aw_dualweapon
// -----------------------------------------------------------------------------
/*
    Console fallback: gives every party member who learned an Arcane Warrior
    copy of a Dual-Weapon talent the original ability as well.

    Usage (developer console):

        runscript aw_dualweapon

    Normally not needed: the equip event does the same.
*/
// -----------------------------------------------------------------------------

#include "aw_dualweapon_h"

void main()
{
    object[] arParty = GetPartyList();
    int nSize = GetArraySize(arParty);
    int nGranted = 0;
    int i;

    for (i = 0; i < nSize; i++)
    {
        AW_RemoveWithoutArcaneWarrior(arParty[i]);
        nGranted += AW_GrantDualWeaponTalents(arParty[i]);
    }

    DisplayFloatyMessage(GetMainControlled(),
        "Dual-Weapon talents: " + IntToString(nGranted) + " added",
        FLOATY_MESSAGE, 16777215, 3.0f);  // white
}
