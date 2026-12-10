import HuLaw.Basic

/-! Provision index for 2025-XIII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2025_XIII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "1/(1)" else
  if j == 4 then some "1/(2)" else
  if j == 5 then some "1/(2)/a" else
  if j == 6 then some "1/(2)/b" else
  if j == 7 then some "1/(3)" else
  if j == 8 then some "1/(3)/a" else
  if j == 9 then some "1/(3)/b" else
  if j == 10 then some "1/(3)/c" else
  if j == 11 then some "1/(3)/c/ca" else
  if j == 12 then some "1/(3)/c/cb" else
  if j == 13 then some "1/(3)/c/cc" else
  if j == 14 then some "1/(3)/c/cd" else
  if j == 15 then some "1/(3)/c/ce" else
  if j == 16 then some "1/(3)/c/cf" else
  if j == 17 then some "1/(4)" else
  if j == 18 then some "1/(5)" else
  if j == 19 then some "1/(6)" else
  if j == 20 then some "1/(6)/a" else
  if j == 21 then some "1/(6)/b" else
  if j == 22 then some "1/(6)/c" else
  if j == 23 then some "1/(6)/d" else
  if j == 24 then some "1/(7)" else
  if j == 25 then some "2" else
  if j == 26 then some "3" else
  if j == 27 then some "4" else
  if j == 28 then some "5" else
  none

def p_2025_XIII (i : Nat) : Option String :=
  p_2025_XIII_c0 i

end HuLaw.Keys
