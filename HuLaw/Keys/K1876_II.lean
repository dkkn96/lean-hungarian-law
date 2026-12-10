import HuLaw.Basic

/-! Provision index for 1876-II. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1876_II_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "preambulum/n:1" else
  if j == 3 then some "preambulum/n:2" else
  if j == 4 then some "preambulum/n:3" else
  if j == 5 then some "preambulum/n:4" else
  if j == 6 then some "preambulum/n:5" else
  if j == 7 then some "preambulum/n:6" else
  if j == 8 then some "preambulum/a" else
  if j == 9 then some "preambulum/b" else
  if j == 10 then some "preambulum/c" else
  none

def p_1876_II (i : Nat) : Option String :=
  p_1876_II_c0 i

end HuLaw.Keys
