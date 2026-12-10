import HuLaw.Basic

/-! Provision index for 2018-XXXV. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2018_XXXV_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "1" else
  if j == 2 then some "2" else
  if j == 3 then some "3" else
  none

def p_2018_XXXV (i : Nat) : Option String :=
  p_2018_XXXV_c0 i

end HuLaw.Keys
