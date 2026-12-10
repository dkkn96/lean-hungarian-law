import HuLaw.Basic

/-! Provision index for 1996-XXXIX. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1996_XXXIX_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "1/(1)" else
  if j == 4 then some "1/(2)" else
  if j == 5 then some "1/(2)/a" else
  if j == 6 then some "1/(2)/b" else
  if j == 7 then some "1/(2)/c" else
  if j == 8 then some "1/(3)" else
  if j == 9 then some "2" else
  if j == 10 then some "2/(1)" else
  if j == 11 then some "2/(2)" else
  if j == 12 then some "3" else
  if j == 13 then some "4" else
  if j == 14 then some "5" else
  if j == 15 then some "alcim:1 All persons shall be equal before the International Tribunal" else
  none

def p_1996_XXXIX (i : Nat) : Option String :=
  p_1996_XXXIX_c0 i

end HuLaw.Keys
