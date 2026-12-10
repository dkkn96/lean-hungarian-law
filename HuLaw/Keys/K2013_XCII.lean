import HuLaw.Basic

/-! Provision index for 2013-XCII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2013_XCII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "part:1-21. §" else
  if j == 2 then some "22" else
  if j == 3 then some "23" else
  if j == 4 then some "24" else
  if j == 5 then some "24/(1)" else
  if j == 6 then some "24/(2)" else
  if j == 7 then some "melleklet:1" else
  none

def p_2013_XCII (i : Nat) : Option String :=
  p_2013_XCII_c0 i

end HuLaw.Keys
