import HuLaw.Basic

/-! Provision index for 1874-XXX. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1874_XXX_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "1" else
  if j == 2 then some "1/a" else
  if j == 3 then some "1/b" else
  if j == 4 then some "1/c" else
  if j == 5 then some "1/c/aa" else
  if j == 6 then some "1/c/bb" else
  if j == 7 then some "1/c/cc" else
  if j == 8 then some "1/c/dd" else
  if j == 9 then some "1/c/ee" else
  if j == 10 then some "1/d" else
  if j == 11 then some "1/e" else
  if j == 12 then some "1/f" else
  if j == 13 then some "2" else
  none

def p_1874_XXX (i : Nat) : Option String :=
  p_1874_XXX_c0 i

end HuLaw.Keys
