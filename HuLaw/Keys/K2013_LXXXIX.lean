import HuLaw.Basic

/-! Provision index for 2013-LXXXIX. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2013_LXXXIX_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "part:1-56. §" else
  if j == 2 then some "57" else
  if j == 3 then some "57/(1)" else
  if j == 4 then some "57/(2)" else
  if j == 5 then some "58" else
  if j == 6 then some "58/(1)" else
  if j == 7 then some "58/(2)" else
  if j == 8 then some "58/(3)" else
  if j == 9 then some "58/(4)" else
  if j == 10 then some "58/(5)" else
  if j == 11 then some "59" else
  if j == 12 then some "59/a" else
  if j == 13 then some "59/b" else
  if j == 14 then some "59/c" else
  if j == 15 then some "60" else
  none

def p_2013_LXXXIX (i : Nat) : Option String :=
  p_2013_LXXXIX_c0 i

end HuLaw.Keys
