import HuLaw.Basic

/-! Provision index for 2012-LXXVIII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2012_LXXVIII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "1" else
  if j == 2 then some "2" else
  if j == 3 then some "3" else
  if j == 4 then some "4" else
  if j == 5 then some "4/n:1" else
  if j == 6 then some "4/n:2" else
  if j == 7 then some "4/n:3" else
  if j == 8 then some "4/n:4" else
  if j == 9 then some "4/n:5" else
  if j == 10 then some "4/n:6" else
  if j == 11 then some "4/n:7" else
  if j == 12 then some "4/n:8" else
  if j == 13 then some "4/n:9" else
  if j == 14 then some "4/n:10" else
  if j == 15 then some "4/n:11" else
  if j == 16 then some "4/n:12" else
  if j == 17 then some "4/n:13" else
  if j == 18 then some "4/n:14" else
  if j == 19 then some "4/n:15" else
  if j == 20 then some "5" else
  if j == 21 then some "5/(1)" else
  if j == 22 then some "5/(2)" else
  if j == 23 then some "5/(3)" else
  if j == 24 then some "5/(4)" else
  if j == 25 then some "5/(5)" else
  none

def p_2012_LXXVIII (i : Nat) : Option String :=
  p_2012_LXXVIII_c0 i

end HuLaw.Keys
