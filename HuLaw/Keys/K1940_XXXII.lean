import HuLaw.Basic

/-! Provision index for 1940-XXXII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1940_XXXII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "2" else
  if j == 4 then some "cikk:I" else
  if j == 5 then some "cikk:II" else
  if j == 6 then some "cikk:III" else
  if j == 7 then some "cikk:IV" else
  if j == 8 then some "cikk:IV/b" else
  if j == 9 then some "cikk:V" else
  if j == 10 then some "3" else
  none

def p_1940_XXXII (i : Nat) : Option String :=
  p_1940_XXXII_c0 i

end HuLaw.Keys
