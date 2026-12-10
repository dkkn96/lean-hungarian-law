import HuLaw.Basic

/-! Provision index for 2021-XX. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2021_XX_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "alcim:1 A Nemzeti Egészségügyi és Orvosképzésért Alapítvány" else
  if j == 3 then some "1" else
  if j == 4 then some "1/(1)" else
  if j == 5 then some "1/(2)" else
  if j == 6 then some "1/(3)" else
  if j == 7 then some "1/(4)" else
  if j == 8 then some "1/(5)" else
  if j == 9 then some "alcim:2 Az Alapítvány részére történő vagyonjuttatás" else
  if j == 10 then some "2" else
  if j == 11 then some "2/(1)" else
  if j == 12 then some "2/(2)" else
  if j == 13 then some "2/(3)" else
  if j == 14 then some "2/(4)" else
  if j == 15 then some "2/(5)" else
  if j == 16 then some "2/(6)" else
  if j == 17 then some "2/(7)" else
  if j == 18 then some "2/(8)" else
  if j == 19 then some "3" else
  if j == 20 then some "3/(1)" else
  if j == 21 then some "3/(2)" else
  if j == 22 then some "3/(3)" else
  if j == 23 then some "3/(4)" else
  if j == 24 then some "3/A" else
  if j == 25 then some "3/A/(1)" else
  if j == 26 then some "3/A/(2)" else
  if j == 27 then some "3/B" else
  if j == 28 then some "3/B/(1)" else
  if j == 29 then some "3/B/(2)" else
  if j == 30 then some "4" else
  if j == 31 then some "alcim:3 Az Egyetem részére történő vagyonjuttatás" else
  if j == 32 then some "5" else
  if j == 33 then some "5/(1)" else
  if j == 34 then some "5/(1a)" else
  if j == 35 then some "5/(1b)" else
  if j == 36 then some "5/(1c)" else
  if j == 37 then some "5/(1d)" else
  if j == 38 then some "5/(1e)" else
  if j == 39 then some "5/(1f)" else
  if j == 40 then some "5/(1g)" else
  if j == 41 then some "5/(1h)" else
  if j == 42 then some "5/(2)" else
  if j == 43 then some "5/(3)" else
  if j == 44 then some "5/(4)" else
  if j == 45 then some "5/(4a)" else
  if j == 46 then some "5/(5)" else
  if j == 47 then some "5/(5a)" else
  if j == 48 then some "5/(6)" else
  if j == 49 then some "5/(7)" else
  if j == 50 then some "6" else
  if j == 51 then some "6/A" else
  if j == 52 then some "6/B" else
  if j == 53 then some "6/C" else
  if j == 54 then some "6/D" else
  if j == 55 then some "6/E" else
  if j == 56 then some "6/F" else
  if j == 57 then some "6/G" else
  if j == 58 then some "6/H" else
  if j == 59 then some "6/I" else
  if j == 60 then some "alcim:4 Záró rendelkezések" else
  if j == 61 then some "7" else
  if j == 62 then some "7/(1)" else
  if j == 63 then some "7/(2)" else
  none

def p_2021_XX_c1 (j : Nat) : Option String :=
  if j == 0 then some "7/A" else
  if j == 1 then some "7/A/a" else
  if j == 2 then some "7/A/b" else
  if j == 3 then some "7/A/c" else
  if j == 4 then some "7/B" else
  if j == 5 then some "7/B/a" else
  if j == 6 then some "7/B/b" else
  if j == 7 then some "7/B/c" else
  if j == 8 then some "8" else
  if j == 9 then some "9" else
  if j == 10 then some "melleklet:1" else
  if j == 11 then some "melleklet:2" else
  if j == 12 then some "melleklet:3" else
  none

def p_2021_XX (i : Nat) : Option String :=
  if i < 64 then p_2021_XX_c0 i else p_2021_XX_c1 (i - 64)

end HuLaw.Keys
