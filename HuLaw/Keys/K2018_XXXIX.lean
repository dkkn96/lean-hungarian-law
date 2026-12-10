import HuLaw.Basic

/-! Provision index for 2018-XXXIX. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2018_XXXIX_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "part:1-6. §" else
  if j == 2 then some "7" else
  if j == 3 then some "8" else
  none

def p_2018_XXXIX (i : Nat) : Option String :=
  p_2018_XXXIX_c0 i

end HuLaw.Keys
