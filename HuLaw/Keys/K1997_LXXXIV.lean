import HuLaw.Basic

/-! Provision index for 1997-LXXXIV. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1997_LXXXIV_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "part:1-12. §" else
  if j == 2 then some "13" else
  if j == 3 then some "13/(1)" else
  if j == 4 then some "13/(2)" else
  if j == 5 then some "13/(4)" else
  if j == 6 then some "13/(5)" else
  if j == 7 then some "13/(6)" else
  none

def p_1997_LXXXIV (i : Nat) : Option String :=
  p_1997_LXXXIV_c0 i

end HuLaw.Keys
