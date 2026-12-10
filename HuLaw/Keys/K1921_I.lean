import HuLaw.Basic

/-! Provision index for 1921-I. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1921_I_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "2" else
  if j == 4 then some "cikk:1" else
  if j == 5 then some "cikk:2" else
  if j == 6 then some "cikk:3" else
  if j == 7 then some "cikk:4" else
  if j == 8 then some "cikk:5" else
  if j == 9 then some "cikk:5/n:1" else
  if j == 10 then some "cikk:5/n:2" else
  if j == 11 then some "3" else
  if j == 12 then some "4" else
  if j == 13 then some "5" else
  none

def p_1921_I (i : Nat) : Option String :=
  p_1921_I_c0 i

end HuLaw.Keys
