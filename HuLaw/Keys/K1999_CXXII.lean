import HuLaw.Basic

/-! Provision index for 1999-CXXII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1999_CXXII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "preambulum/(2)" else
  if j == 3 then some "preambulum/(3)" else
  if j == 4 then some "preambulum/(4)" else
  if j == 5 then some "preambulum/(2)/a" else
  if j == 6 then some "preambulum/(2)/b" else
  if j == 7 then some "preambulum/(5)" else
  if j == 8 then some "preambulum/(6)" else
  if j == 9 then some "preambulum/(7)" else
  none

def p_1999_CXXII (i : Nat) : Option String :=
  p_1999_CXXII_c0 i

end HuLaw.Keys
