import HuLaw.Basic

/-! Provision index for 2012-CII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2012_CII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "1/n:1" else
  if j == 4 then some "1/n:2" else
  if j == 5 then some "1/n:3" else
  if j == 6 then some "1/n:4" else
  if j == 7 then some "1/n:5" else
  if j == 8 then some "1/n:6" else
  if j == 9 then some "1/n:7" else
  if j == 10 then some "1/n:8" else
  if j == 11 then some "2" else
  if j == 12 then some "2/(1)" else
  if j == 13 then some "2/(2)" else
  if j == 14 then some "3" else
  if j == 15 then some "3/(1)" else
  if j == 16 then some "3/(2)" else
  if j == 17 then some "4" else
  if j == 18 then some "4/(1)" else
  if j == 19 then some "4/(2)" else
  if j == 20 then some "5" else
  if j == 21 then some "5/(1)" else
  if j == 22 then some "5/(1)/a" else
  if j == 23 then some "5/(1)/b" else
  if j == 24 then some "5/(1)/c" else
  if j == 25 then some "5/(2)" else
  if j == 26 then some "5/(2)/a" else
  if j == 27 then some "5/(2)/b" else
  if j == 28 then some "5/(2)/c" else
  if j == 29 then some "5/(3)" else
  if j == 30 then some "5/(3)/a" else
  if j == 31 then some "5/(3)/b" else
  if j == 32 then some "5/(4)" else
  if j == 33 then some "5/(5)" else
  if j == 34 then some "5/(6)" else
  if j == 35 then some "5/(7)" else
  if j == 36 then some "5/(8)" else
  if j == 37 then some "5/(9)" else
  if j == 38 then some "5/(10)" else
  if j == 39 then some "5/(11)" else
  if j == 40 then some "5/(12)" else
  if j == 41 then some "5/(13)" else
  if j == 42 then some "5/(14)" else
  if j == 43 then some "5/(15)" else
  if j == 44 then some "5/(16)" else
  if j == 45 then some "5/(17)" else
  if j == 46 then some "5/(18)" else
  if j == 47 then some "5/(19)" else
  if j == 48 then some "5/(20)" else
  if j == 49 then some "6" else
  if j == 50 then some "6/(1)" else
  if j == 51 then some "6/(2)" else
  if j == 52 then some "6/(3)" else
  if j == 53 then some "6/(4)" else
  if j == 54 then some "7" else
  if j == 55 then some "7/(1)" else
  if j == 56 then some "7/(2)" else
  if j == 57 then some "8" else
  if j == 58 then some "8/A" else
  if j == 59 then some "8/A/a" else
  if j == 60 then some "8/A/b" else
  if j == 61 then some "9" else
  none

def p_2012_CII (i : Nat) : Option String :=
  p_2012_CII_c0 i

end HuLaw.Keys
