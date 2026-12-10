import HuLaw.Basic

/-! Provision index for 2016-XXVIII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2016_XXVIII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "1" else
  if j == 2 then some "2" else
  if j == 3 then some "3" else
  if j == 4 then some "cikk:1" else
  if j == 5 then some "cikk:1/(1)" else
  if j == 6 then some "cikk:1/(2)" else
  if j == 7 then some "cikk:2" else
  if j == 8 then some "cikk:2/(1)" else
  if j == 9 then some "cikk:2/(2)" else
  if j == 10 then some "cikk:2/(3)" else
  if j == 11 then some "cikk:2/(4)" else
  if j == 12 then some "cikk:2/(5)" else
  if j == 13 then some "cikk:3" else
  if j == 14 then some "cikk:3/(1)" else
  if j == 15 then some "cikk:3/(2)" else
  if j == 16 then some "cikk:4" else
  if j == 17 then some "cikk:4/(1)" else
  if j == 18 then some "cikk:4/(2)" else
  if j == 19 then some "cikk:4/(3)" else
  if j == 20 then some "cikk:4/n:1" else
  if j == 21 then some "cikk:4/n:2" else
  if j == 22 then some "cikk:4/(4)" else
  if j == 23 then some "cikk:4/(5)" else
  if j == 24 then some "cikk:4/n:3" else
  if j == 25 then some "cikk:4/n:4" else
  if j == 26 then some "4" else
  if j == 27 then some "4/(1)" else
  if j == 28 then some "4/(2)" else
  if j == 29 then some "4/(3)" else
  if j == 30 then some "4/(4)" else
  if j == 31 then some "4/(5)" else
  none

def p_2016_XXVIII (i : Nat) : Option String :=
  p_2016_XXVIII_c0 i

end HuLaw.Keys
