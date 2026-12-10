import HuLaw.Basic

/-! Provision index for 2007-XXX. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2007_XXX_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "1" else
  if j == 2 then some "2" else
  if j == 3 then some "3" else
  if j == 4 then some "4" else
  if j == 5 then some "4/(1)" else
  if j == 6 then some "4/(2)" else
  if j == 7 then some "4/(3)" else
  if j == 8 then some "part:MELLÉKLETEK JEGYZÉKE" else
  if j == 9 then some "melleklet:I" else
  if j == 10 then some "melleklet:iia" else
  if j == 11 then some "melleklet:iib" else
  if j == 12 then some "melleklet:III" else
  if j == 13 then some "melleklet:IV" else
  if j == 14 then some "melleklet:V" else
  none

def p_2007_XXX (i : Nat) : Option String :=
  p_2007_XXX_c0 i

end HuLaw.Keys
