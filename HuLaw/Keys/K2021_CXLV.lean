import HuLaw.Basic

/-! Provision index for 2021-CXLV. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2021_CXLV_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "alcim:1 A törvény hatálya" else
  if j == 3 then some "1" else
  if j == 4 then some "1/a" else
  if j == 5 then some "1/b" else
  if j == 6 then some "1/c" else
  if j == 7 then some "alcim:2 Értelmező rendelkezések" else
  if j == 8 then some "2" else
  if j == 9 then some "2/a" else
  if j == 10 then some "2/a/aa" else
  if j == 11 then some "2/a/ab" else
  if j == 12 then some "2/a/ac" else
  if j == 13 then some "2/b" else
  if j == 14 then some "2/b/ba" else
  if j == 15 then some "2/b/bb" else
  if j == 16 then some "2/c" else
  if j == 17 then some "alcim:3 A kompenzációra való jogosultság megállapítása" else
  if j == 18 then some "3" else
  if j == 19 then some "3/(1)" else
  if j == 20 then some "3/(2)" else
  if j == 21 then some "3/(3)" else
  if j == 22 then some "3/(3)/a" else
  if j == 23 then some "3/(3)/b" else
  if j == 24 then some "3/(3)/b/ba" else
  if j == 25 then some "3/(3)/b/bb" else
  if j == 26 then some "3/(3)/c" else
  if j == 27 then some "3/(4)" else
  if j == 28 then some "3/(5)" else
  if j == 29 then some "3/(6)" else
  if j == 30 then some "3/(7)" else
  if j == 31 then some "3/(8)" else
  if j == 32 then some "3/(9)" else
  if j == 33 then some "3/(10)" else
  if j == 34 then some "3/(11)" else
  if j == 35 then some "alcim:4 A kompenzáció módja" else
  if j == 36 then some "4" else
  if j == 37 then some "4/(1)" else
  if j == 38 then some "4/(1)/a" else
  if j == 39 then some "4/(1)/b" else
  if j == 40 then some "4/(1)/c" else
  if j == 41 then some "4/(2)" else
  if j == 42 then some "4/(2)/a" else
  if j == 43 then some "4/(2)/b" else
  if j == 44 then some "4/(3)" else
  if j == 45 then some "4/(4)" else
  if j == 46 then some "4/(5)" else
  if j == 47 then some "4/(6)" else
  if j == 48 then some "alcim:5 A pénzbeli kompenzációs eljárás szabályai" else
  if j == 49 then some "5" else
  if j == 50 then some "5/(1)" else
  if j == 51 then some "5/(2)" else
  if j == 52 then some "5/(3)" else
  if j == 53 then some "alcim:6 A földterület-juttatási eljárás szabályai" else
  if j == 54 then some "6" else
  if j == 55 then some "6/(1)" else
  if j == 56 then some "6/(2)" else
  if j == 57 then some "6/(3)" else
  if j == 58 then some "6/(4)" else
  if j == 59 then some "6/(5)" else
  if j == 60 then some "7" else
  if j == 61 then some "7/(1)" else
  if j == 62 then some "7/(1)/a" else
  if j == 63 then some "7/(1)/b" else
  none

def p_2021_CXLV_c1 (j : Nat) : Option String :=
  if j == 0 then some "7/(2)" else
  if j == 1 then some "7/(3)" else
  if j == 2 then some "7/(4)" else
  if j == 3 then some "7/(4)/a" else
  if j == 4 then some "7/(4)/b" else
  if j == 5 then some "7/(4)/c" else
  if j == 6 then some "7/(4)/d" else
  if j == 7 then some "7/(5)" else
  if j == 8 then some "7/(6)" else
  if j == 9 then some "7/(7)" else
  if j == 10 then some "7/(8)" else
  if j == 11 then some "7/(9)" else
  if j == 12 then some "7/(9)/a" else
  if j == 13 then some "7/(9)/b" else
  if j == 14 then some "7/(10)" else
  if j == 15 then some "7/(10)/a" else
  if j == 16 then some "7/(10)/b" else
  if j == 17 then some "7/(10)/c" else
  if j == 18 then some "7/(11)" else
  if j == 19 then some "7/(12)" else
  if j == 20 then some "7/(13)" else
  if j == 21 then some "8" else
  if j == 22 then some "8/A" else
  if j == 23 then some "alcim:7 Záró rendelkezések" else
  if j == 24 then some "9" else
  if j == 25 then some "10" else
  if j == 26 then some "11" else
  if j == 27 then some "12" else
  if j == 28 then some "melleklet:1" else
  if j == 29 then some "melleklet:2" else
  if j == 30 then some "melleklet:3" else
  none

def p_2021_CXLV (i : Nat) : Option String :=
  if i < 64 then p_2021_CXLV_c0 i else p_2021_CXLV_c1 (i - 64)

end HuLaw.Keys
