import HuLaw.Basic

/-! Provision index for 1993-XVII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1993_XVII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "part:1-43. §" else
  if j == 2 then some "44" else
  if j == 3 then some "part:45-63. §" else
  if j == 4 then some "64" else
  if j == 5 then some "65" else
  if j == 6 then some "66" else
  if j == 7 then some "67" else
  if j == 8 then some "68" else
  if j == 9 then some "part:69-75. §" else
  if j == 10 then some "part:76-80. §" else
  if j == 11 then some "part:81-87. §" else
  if j == 12 then some "part:88-89. §" else
  if j == 13 then some "part:90-102. §" else
  if j == 14 then some "103" else
  if j == 15 then some "103/(1)" else
  if j == 16 then some "103/(2)" else
  if j == 17 then some "103/(3)" else
  if j == 18 then some "103/(4)" else
  if j == 19 then some "103/(5)" else
  none

def p_1993_XVII (i : Nat) : Option String :=
  p_1993_XVII_c0 i

end HuLaw.Keys
