import HuLaw.Basic

/-! Provision index for 2013-CXXI. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2013_CXXI_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "part:1-19. §" else
  if j == 2 then some "part:20-23. §" else
  if j == 3 then some "part:24-36. §" else
  if j == 4 then some "part:24-36. §/alcim:4 Záró rendelkezések" else
  if j == 5 then some "37" else
  if j == 6 then some "38" else
  if j == 7 then some "39" else
  none

def p_2013_CXXI (i : Nat) : Option String :=
  p_2013_CXXI_c0 i

end HuLaw.Keys
