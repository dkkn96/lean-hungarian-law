import HuLaw.Basic

/-! Provision index for 2012-III. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2012_III_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "1" else
  if j == 2 then some "2" else
  if j == 3 then some "3" else
  if j == 4 then some "4" else
  if j == 5 then some "4/(1)" else
  if j == 6 then some "4/(2)" else
  if j == 7 then some "4/(3)" else
  if j == 8 then some "4/(4)" else
  if j == 9 then some "resz:II KOMPENZÁCIÓ" else
  if j == 10 then some "resz:II KOMPENZÁCIÓ/part:|" else
  if j == 11 then some "resz:II KOMPENZÁCIÓ/part:|/alcim:2 sz. levél" else
  none

def p_2012_III (i : Nat) : Option String :=
  p_2012_III_c0 i

end HuLaw.Keys
