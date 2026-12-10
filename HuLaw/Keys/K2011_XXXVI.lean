import HuLaw.Basic

/-! Provision index for 2011-XXXVI. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2011_XXXVI_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "part:1-3. §" else
  if j == 3 then some "part:4-6. §" else
  if j == 4 then some "part:7-8. §" else
  if j == 5 then some "part:9-11. §" else
  if j == 6 then some "part:12-13. §" else
  if j == 7 then some "part:12-13. §/alcim:5 Az Ideiglenes Szenátus" else
  if j == 8 then some "14" else
  if j == 9 then some "14/(1)" else
  if j == 10 then some "14/(2)" else
  if j == 11 then some "14/(3)" else
  if j == 12 then some "14/(4)" else
  if j == 13 then some "14/(5)" else
  if j == 14 then some "14/(6)" else
  if j == 15 then some "14/(7)" else
  if j == 16 then some "14/(8)" else
  if j == 17 then some "14/(9)" else
  if j == 18 then some "14/(10)" else
  if j == 19 then some "14/(11)" else
  if j == 20 then some "15" else
  if j == 21 then some "15/(1)" else
  if j == 22 then some "15/(2)" else
  if j == 23 then some "15/(3)" else
  if j == 24 then some "part:12-13. §/fejezet:III ZÁRÓ RENDELKEZÉSEK" else
  if j == 25 then some "16" else
  if j == 26 then some "16/(1)" else
  if j == 27 then some "16/(2)" else
  if j == 28 then some "part:17-18. §" else
  if j == 29 then some "19" else
  if j == 30 then some "20" else
  none

def p_2011_XXXVI (i : Nat) : Option String :=
  p_2011_XXXVI_c0 i

end HuLaw.Keys
