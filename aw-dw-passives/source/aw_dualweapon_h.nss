// -----------------------------------------------------------------------------
// aw_dualweapon_h
// -----------------------------------------------------------------------------
/*
    Arcane Warriors can learn copies of the four Dual-Weapon talents in their
    own talent tree (ABI_base_awdual.gda, spell points).

    The copy of Finesse works on its own: its bonus comes from passive_id, which
    the engine applies. The others do not: the game checks for the original
    abilities by their IDs (off-hand damage for Training, bleeding for Expert,
    Mastery's effects). So a creature that learned one of these copies also gets
    the original. The copies of Expert and Mastery have no passive of their own,
    so the original's passive applies once.
*/
// -----------------------------------------------------------------------------

#include "core_h"

// The Arcane Warrior copies (rows of ABI_base_awdual.gda). 316000-316999 is used by no
// other ability table in the library; Dain's Fixes takes 310010-310031.
const int AW_DUAL_WEAPON_TRAINING = 316000;
const int AW_DUAL_WEAPON_FINESSE  = 316001;
const int AW_DUAL_WEAPON_EXPERT   = 316002;
const int AW_DUAL_WEAPON_MASTER   = 316003;

// Give the original nOriginal to a creature that learned the copy nCopy.
// Returns TRUE if it was added now.
int AW_GrantOriginal(object oCreature, int nCopy, int nOriginal)
{
    if (HasAbility(oCreature, nCopy) && !HasAbility(oCreature, nOriginal))
    {
        AddAbility(oCreature, nOriginal);
        return TRUE;
    }
    return FALSE;
}

// Give a creature the originals of the copies it learned. Returns how many were added.
int AW_GrantDualWeaponTalents(object oCreature)
{
    if (!IsObjectValid(oCreature))
        return 0;

    int nAdded = 0;
    nAdded += AW_GrantOriginal(oCreature, AW_DUAL_WEAPON_TRAINING, ABILITY_TALENT_DUAL_WEAPON_TRAINING);
    nAdded += AW_GrantOriginal(oCreature, AW_DUAL_WEAPON_EXPERT, ABILITY_TALENT_DUAL_WEAPON_EXPERT);
    nAdded += AW_GrantOriginal(oCreature, AW_DUAL_WEAPON_MASTER, ABILITY_TALENT_DUAL_WEAPON_MASTER);
    return nAdded;
}

// Remove nAbility if the creature has it. Returns TRUE if it was removed.
int AW_Remove(object oCreature, int nAbility)
{
    if (HasAbility(oCreature, nAbility))
    {
        RemoveAbility(oCreature, nAbility);
        return TRUE;
    }
    return FALSE;
}

// Safety net for respecs that do not know this mod: a mage who is no longer an Arcane
// Warrior loses the copies (one point back each) and the originals they brought (free,
// so nothing back; a mage has them only through this mod). Returns the points given back.
int AW_RemoveWithoutArcaneWarrior(object oCreature)
{
    if (!IsObjectValid(oCreature)
        || GetCreatureCoreClass(oCreature) != CLASS_WIZARD
        || HasAbility(oCreature, ABILITY_SPELL_HIDDEN_ARCANE_WARRIOR))
        return 0;

    int nPoints = 0;
    nPoints += AW_Remove(oCreature, AW_DUAL_WEAPON_TRAINING);
    nPoints += AW_Remove(oCreature, AW_DUAL_WEAPON_FINESSE);
    nPoints += AW_Remove(oCreature, AW_DUAL_WEAPON_EXPERT);
    nPoints += AW_Remove(oCreature, AW_DUAL_WEAPON_MASTER);
    AW_Remove(oCreature, ABILITY_TALENT_DUAL_WEAPON_TRAINING);
    AW_Remove(oCreature, ABILITY_TALENT_DUAL_WEAPON_EXPERT);
    AW_Remove(oCreature, ABILITY_TALENT_DUAL_WEAPON_MASTER);

    if (nPoints > 0)
    {
        int nUnspent = GetCreatureAttribute(oCreature, PROPERTY_SIMPLE_TALENT_POINTS, PROPERTY_VALUE_TOTAL);
        SetCreatureProperty(oCreature, PROPERTY_SIMPLE_TALENT_POINTS, IntToFloat(nUnspent + nPoints));
        SetCanLevelUp(oCreature, Chargen_HasPointsToSpend(oCreature));
    }
    return nPoints;
}

// Both, for one creature: first the safety net, then the originals for the copies kept.
void AW_UpdateCreature(object oCreature)
{
    AW_RemoveWithoutArcaneWarrior(oCreature);
    AW_GrantDualWeaponTalents(oCreature);
}
