import HuLaw.Basic

/-! Provision index for 2025-XIV. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2025_XIV_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "1/(1)" else
  if j == 4 then some "1/(2)" else
  if j == 5 then some "1/(2)/a" else
  if j == 6 then some "1/(2)/b" else
  if j == 7 then some "1/(2)/c" else
  if j == 8 then some "1/(2)/c/ca" else
  if j == 9 then some "1/(2)/c/cb" else
  if j == 10 then some "1/(2)/c/cc" else
  if j == 11 then some "1/(2)/c/cd" else
  if j == 12 then some "1/(2)/c/ce" else
  if j == 13 then some "1/(2)/c/cf" else
  if j == 14 then some "1/(3)" else
  if j == 15 then some "1/(3)/a" else
  if j == 16 then some "1/(3)/b" else
  if j == 17 then some "1/(4)" else
  if j == 18 then some "1/(4)/a" else
  if j == 19 then some "1/(4)/b" else
  if j == 20 then some "1/(5)" else
  if j == 21 then some "1/(6)" else
  if j == 22 then some "1/(7)" else
  if j == 23 then some "1/(7)/a" else
  if j == 24 then some "1/(7)/b" else
  if j == 25 then some "1/(7)/c" else
  if j == 26 then some "1/(7)/d" else
  if j == 27 then some "1/(8)" else
  if j == 28 then some "2" else
  if j == 29 then some "3" else
  if j == 30 then some "4" else
  if j == 31 then some "4/a" else
  if j == 32 then some "4/b" else
  if j == 33 then some "4/c" else
  if j == 34 then some "4/d" else
  none

def p_2025_XIV (i : Nat) : Option String :=
  p_2025_XIV_c0 i

end HuLaw.Keys
