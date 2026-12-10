import HuLaw.Basic

/-! Provision index for 2020-XVI. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2020_XVI_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "1/a" else
  if j == 4 then some "1/b" else
  if j == 5 then some "1/c" else
  if j == 6 then some "1/d" else
  if j == 7 then some "1/e" else
  if j == 8 then some "1/f" else
  if j == 9 then some "1/g" else
  if j == 10 then some "1/h" else
  if j == 11 then some "1/i" else
  if j == 12 then some "1/j" else
  if j == 13 then some "1/A" else
  if j == 14 then some "1/A/(1)" else
  if j == 15 then some "1/A/(2)" else
  if j == 16 then some "1/B" else
  if j == 17 then some "1/B/(1)" else
  if j == 18 then some "1/B/(2)" else
  if j == 19 then some "2" else
  if j == 20 then some "3" else
  if j == 21 then some "4" else
  if j == 22 then some "5" else
  if j == 23 then some "6" else
  if j == 24 then some "7" else
  if j == 25 then some "8" else
  none

def p_2020_XVI (i : Nat) : Option String :=
  p_2020_XVI_c0 i

end HuLaw.Keys
