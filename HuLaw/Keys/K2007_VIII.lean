import HuLaw.Basic

/-! Provision index for 2007-VIII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2007_VIII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "1" else
  if j == 2 then some "2" else
  if j == 3 then some "3" else
  if j == 4 then some "3/(1)" else
  if j == 5 then some "3/(2)" else
  if j == 6 then some "3/(3)" else
  if j == 7 then some "3/(4)" else
  if j == 8 then some "part:20070000000008_2" else
  none

def p_2007_VIII (i : Nat) : Option String :=
  p_2007_VIII_c0 i

end HuLaw.Keys
