import HuLaw.Basic

/-! Provision index for 1999-LXIV. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1999_LXIV_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "1/(1)" else
  if j == 4 then some "1/(2)" else
  if j == 5 then some "1/(3)" else
  if j == 6 then some "2" else
  if j == 7 then some "2/(1)" else
  if j == 8 then some "2/(2)" else
  if j == 9 then some "3" else
  if j == 10 then some "3/(1)" else
  if j == 11 then some "3/(2)" else
  if j == 12 then some "4" else
  if j == 13 then some "4/(1)" else
  if j == 14 then some "4/(2)" else
  if j == 15 then some "5" else
  if j == 16 then some "5/(1)" else
  if j == 17 then some "5/(2)" else
  if j == 18 then some "5/(3)" else
  if j == 19 then some "6" else
  if j == 20 then some "6/(1)" else
  if j == 21 then some "6/(2)" else
  if j == 22 then some "6/(3)" else
  if j == 23 then some "7" else
  if j == 24 then some "7/(1)" else
  if j == 25 then some "7/(2)" else
  if j == 26 then some "7/(3)" else
  if j == 27 then some "7/(4)" else
  if j == 28 then some "7/(5)" else
  none

def p_1999_LXIV (i : Nat) : Option String :=
  p_1999_LXIV_c0 i

end HuLaw.Keys
