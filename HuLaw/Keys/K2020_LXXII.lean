import HuLaw.Basic

/-! Provision index for 2020-LXXII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2020_LXXII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "alcim:1 A Színház- és Filmművészetért Alapítvány" else
  if j == 3 then some "1" else
  if j == 4 then some "1/(1)" else
  if j == 5 then some "1/(2)" else
  if j == 6 then some "1/(3)" else
  if j == 7 then some "1/(4)" else
  if j == 8 then some "2" else
  if j == 9 then some "alcim:2 Az Alapítvány részére történő vagyonjuttatás" else
  if j == 10 then some "3" else
  if j == 11 then some "3/(1)" else
  if j == 12 then some "3/(2)" else
  if j == 13 then some "3/(3)" else
  if j == 14 then some "3/A" else
  if j == 15 then some "3/A/(1)" else
  if j == 16 then some "3/A/(2)" else
  if j == 17 then some "3/B" else
  if j == 18 then some "3/C" else
  if j == 19 then some "3/C/(1)" else
  if j == 20 then some "3/C/(2)" else
  if j == 21 then some "3/C/(3)" else
  if j == 22 then some "3/C/(4)" else
  if j == 23 then some "3/C/(5)" else
  if j == 24 then some "3/C/(6)" else
  if j == 25 then some "3/D" else
  if j == 26 then some "3/D/(1)" else
  if j == 27 then some "3/D/(2)" else
  if j == 28 then some "3/E" else
  if j == 29 then some "3/E/(1)" else
  if j == 30 then some "3/E/(2)" else
  if j == 31 then some "3/E/(3)" else
  if j == 32 then some "3/F" else
  if j == 33 then some "3/F/(1)" else
  if j == 34 then some "3/F/(2)" else
  if j == 35 then some "3/F/(3)" else
  if j == 36 then some "3/F/(4)" else
  if j == 37 then some "3/G" else
  if j == 38 then some "3/G/(1)" else
  if j == 39 then some "3/G/(2)" else
  if j == 40 then some "3/H" else
  if j == 41 then some "3/H/(1)" else
  if j == 42 then some "3/H/(2)" else
  if j == 43 then some "3/H/(3)" else
  if j == 44 then some "3/H/(4)" else
  if j == 45 then some "3/I" else
  if j == 46 then some "3/I/(1)" else
  if j == 47 then some "3/I/(2)" else
  if j == 48 then some "3/J" else
  if j == 49 then some "3/J/(1)" else
  if j == 50 then some "3/J/(2)" else
  if j == 51 then some "3/J/(3)" else
  if j == 52 then some "3/J/(4)" else
  if j == 53 then some "3/K" else
  if j == 54 then some "3/K/(1)" else
  if j == 55 then some "3/K/(2)" else
  if j == 56 then some "alcim:3 Az Egyetem részére történő vagyonjuttatás" else
  if j == 57 then some "4" else
  if j == 58 then some "4/(1)" else
  if j == 59 then some "4/(2)" else
  if j == 60 then some "4/(3)" else
  if j == 61 then some "4/(4)" else
  if j == 62 then some "4/(5)" else
  if j == 63 then some "4/(6)" else
  none

def p_2020_LXXII_c1 (j : Nat) : Option String :=
  if j == 0 then some "4/(7)" else
  if j == 1 then some "5" else
  if j == 2 then some "5/(1)" else
  if j == 3 then some "5/(2)" else
  if j == 4 then some "5/(3)" else
  if j == 5 then some "5/(4)" else
  if j == 6 then some "alcim:4 Záró rendelkezések" else
  if j == 7 then some "6" else
  if j == 8 then some "6/(1)" else
  if j == 9 then some "6/(2)" else
  if j == 10 then some "6/(3)" else
  if j == 11 then some "7" else
  if j == 12 then some "7/(1)" else
  if j == 13 then some "7/(2)" else
  if j == 14 then some "8" else
  if j == 15 then some "9" else
  if j == 16 then some "melleklet:1" else
  if j == 17 then some "melleklet:2" else
  if j == 18 then some "melleklet:3" else
  none

def p_2020_LXXII (i : Nat) : Option String :=
  if i < 64 then p_2020_LXXII_c0 i else p_2020_LXXII_c1 (i - 64)

end HuLaw.Keys
