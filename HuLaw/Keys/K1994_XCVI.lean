import HuLaw.Basic

/-! Provision index for 1994-XCVI. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1994_XCVI_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "resz:1 A MAGYAR KÖZTÁRSASÁG 1993. ÉVI KÖLTSÉGVETÉSÉNEK VÉGREHAJTÁSA" else
  if j == 3 then some "1" else
  if j == 4 then some "2" else
  if j == 5 then some "2/(1)" else
  if j == 6 then some "2/(2)" else
  if j == 7 then some "3" else
  if j == 8 then some "3/a" else
  if j == 9 then some "3/b" else
  if j == 10 then some "4" else
  if j == 11 then some "5" else
  if j == 12 then some "5/n:1" else
  if j == 13 then some "5/n:2" else
  if j == 14 then some "6" else
  if j == 15 then some "6/(1)" else
  if j == 16 then some "6/(2)" else
  if j == 17 then some "6/(3)" else
  if j == 18 then some "6/(3)/a" else
  if j == 19 then some "6/(3)/b" else
  if j == 20 then some "6/(3)/c" else
  if j == 21 then some "6/(4)" else
  if j == 22 then some "6/(5)" else
  if j == 23 then some "6/(6)" else
  if j == 24 then some "6/(7)" else
  if j == 25 then some "6/(7)/a" else
  if j == 26 then some "6/(7)/b" else
  if j == 27 then some "6/(8)" else
  if j == 28 then some "6/(9)" else
  if j == 29 then some "6/(10)" else
  if j == 30 then some "6/(11)" else
  if j == 31 then some "6/(12)" else
  if j == 32 then some "6/(13)" else
  if j == 33 then some "7" else
  if j == 34 then some "7/(1)" else
  if j == 35 then some "7/(2)" else
  if j == 36 then some "7/(3)" else
  if j == 37 then some "7/(4)" else
  if j == 38 then some "7/(5)" else
  if j == 39 then some "8" else
  if j == 40 then some "9" else
  if j == 41 then some "9/(1)" else
  if j == 42 then some "9/(2)" else
  if j == 43 then some "9/(3)" else
  if j == 44 then some "10" else
  if j == 45 then some "11" else
  if j == 46 then some "12" else
  if j == 47 then some "12/(1)" else
  if j == 48 then some "12/(2)" else
  if j == 49 then some "12/(3)" else
  if j == 50 then some "13" else
  if j == 51 then some "14" else
  if j == 52 then some "14/(1)" else
  if j == 53 then some "14/(2)" else
  if j == 54 then some "14/(3)" else
  if j == 55 then some "15" else
  if j == 56 then some "15/(1)" else
  if j == 57 then some "15/(2)" else
  if j == 58 then some "resz:2 Az államadósság köre, kezelése és változása" else
  if j == 59 then some "16" else
  if j == 60 then some "16/(1)" else
  if j == 61 then some "16/(2)" else
  if j == 62 then some "16/(2)/a" else
  if j == 63 then some "16/(2)/b" else
  none

def p_1994_XCVI_c1 (j : Nat) : Option String :=
  if j == 0 then some "16/(2)/c" else
  if j == 1 then some "16/(2)/d" else
  if j == 2 then some "16/(2)/e" else
  if j == 3 then some "17" else
  if j == 4 then some "17/(1)" else
  if j == 5 then some "17/(2)" else
  if j == 6 then some "17/(3)" else
  if j == 7 then some "17/(4)" else
  if j == 8 then some "17/(5)" else
  if j == 9 then some "18" else
  if j == 10 then some "19" else
  if j == 11 then some "19/(1)" else
  if j == 12 then some "19/(1)/a" else
  if j == 13 then some "19/(1)/b" else
  if j == 14 then some "19/(1)/c" else
  if j == 15 then some "19/(1)/d" else
  if j == 16 then some "19/(1)/e" else
  if j == 17 then some "19/(1)/f" else
  if j == 18 then some "19/(1)/g" else
  if j == 19 then some "19/(1)/h" else
  if j == 20 then some "19/(1)/i" else
  if j == 21 then some "19/(2)" else
  if j == 22 then some "19/(3)" else
  if j == 23 then some "19/(4)" else
  if j == 24 then some "20" else
  if j == 25 then some "20/a" else
  if j == 26 then some "21" else
  if j == 27 then some "22" else
  if j == 28 then some "melleklet:1" else
  if j == 29 then some "melleklet:2" else
  if j == 30 then some "melleklet:3-b" else
  if j == 31 then some "melleklet:4" else
  if j == 32 then some "melleklet:5" else
  if j == 33 then some "melleklet:6" else
  if j == 34 then some "melleklet:7" else
  none

def p_1994_XCVI (i : Nat) : Option String :=
  if i < 64 then p_1994_XCVI_c0 i else p_1994_XCVI_c1 (i - 64)

end HuLaw.Keys
