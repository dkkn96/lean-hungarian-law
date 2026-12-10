import HuLaw.Basic

/-! Provision index for 1827-XII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1827_XII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  none

def p_1827_XII (i : Nat) : Option String :=
  p_1827_XII_c0 i

end HuLaw.Keys
