import HuLaw.Basic

/-! Provision index for 2003-XLIX. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2003_XLIX_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "1" else
  if j == 2 then some "1/(1)" else
  if j == 3 then some "1/(2)" else
  if j == 4 then some "1/(3)" else
  if j == 5 then some "1/(4)" else
  if j == 6 then some "1/(5)" else
  if j == 7 then some "1/(6)" else
  if j == 8 then some "1/(7)" else
  if j == 9 then some "1/(8)" else
  if j == 10 then some "1/(9)" else
  if j == 11 then some "part:2-15. §" else
  if j == 12 then some "part:16-17. §" else
  if j == 13 then some "18" else
  if j == 14 then some "18/(1)" else
  if j == 15 then some "18/(3)" else
  if j == 16 then some "19" else
  if j == 17 then some "19/(1)" else
  if j == 18 then some "19/(3)" else
  if j == 19 then some "part:20-31. §" else
  if j == 20 then some "32" else
  if j == 21 then some "33" else
  if j == 22 then some "34" else
  if j == 23 then some "34/(1)" else
  if j == 24 then some "34/(2)" else
  if j == 25 then some "34/(3)" else
  if j == 26 then some "35" else
  if j == 27 then some "35/(1)" else
  if j == 28 then some "35/(3)" else
  if j == 29 then some "36" else
  if j == 30 then some "36/a" else
  if j == 31 then some "36/b" else
  if j == 32 then some "36/c" else
  if j == 33 then some "36/d" else
  if j == 34 then some "36/e" else
  if j == 35 then some "36/f" else
  if j == 36 then some "36/g" else
  none

def p_2003_XLIX (i : Nat) : Option String :=
  p_2003_XLIX_c0 i

end HuLaw.Keys
