import HuLaw.Basic

/-! Provision index for 1902-XVIII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1902_XVIII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "preambulum/n:1902" else
  none

def p_1902_XVIII (i : Nat) : Option String :=
  p_1902_XVIII_c0 i

end HuLaw.Keys
