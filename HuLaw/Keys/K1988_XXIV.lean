import HuLaw.Basic

/-! Provision index for 1988-XXIV. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1988_XXIV_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "fejezet:I Általános rendelkezések" else
  if j == 3 then some "1" else
  if j == 4 then some "1/(1)" else
  if j == 5 then some "1/(2)" else
  if j == 6 then some "1/(3)" else
  if j == 7 then some "1/(4)" else
  if j == 8 then some "2" else
  if j == 9 then some "2/a" else
  if j == 10 then some "2/b" else
  if j == 11 then some "2/c" else
  if j == 12 then some "2/d" else
  if j == 13 then some "2/e" else
  if j == 14 then some "2/f" else
  if j == 15 then some "3" else
  if j == 16 then some "3/(1)" else
  if j == 17 then some "3/(1)/a" else
  if j == 18 then some "3/(1)/b" else
  if j == 19 then some "3/(1)/c" else
  if j == 20 then some "3/(2)" else
  if j == 21 then some "3/(2)/a" else
  if j == 22 then some "3/(2)/b" else
  if j == 23 then some "3/(2)/c" else
  if j == 24 then some "3/(2)/d" else
  if j == 25 then some "3/(2)/e" else
  if j == 26 then some "3/A" else
  if j == 27 then some "3/A/(1)" else
  if j == 28 then some "3/A/(2)" else
  if j == 29 then some "3/B" else
  if j == 30 then some "3/B/(1)" else
  if j == 31 then some "3/B/(1)/a" else
  if j == 32 then some "3/B/(1)/b" else
  if j == 33 then some "3/B/(2)" else
  if j == 34 then some "3/B/(3)" else
  if j == 35 then some "3/B/(4)" else
  if j == 36 then some "4" else
  if j == 37 then some "5" else
  if j == 38 then some "6" else
  if j == 39 then some "fejezet:II Külföldi részvétellel működő társaság alapítása, részesedés szerzése működő" else
  if j == 40 then some "7" else
  if j == 41 then some "8" else
  if j == 42 then some "9" else
  if j == 43 then some "9/(1)" else
  if j == 44 then some "9/(2)" else
  if j == 45 then some "9/(3)" else
  if j == 46 then some "10" else
  if j == 47 then some "11" else
  if j == 48 then some "12" else
  if j == 49 then some "12/(1)" else
  if j == 50 then some "12/(2)" else
  if j == 51 then some "12/(3)" else
  if j == 52 then some "13" else
  if j == 53 then some "13/(1)" else
  if j == 54 then some "13/(2)" else
  if j == 55 then some "fejezet:III A társaságok működési feltételei" else
  if j == 56 then some "14" else
  if j == 57 then some "15" else
  if j == 58 then some "16" else
  if j == 59 then some "17" else
  if j == 60 then some "18" else
  if j == 61 then some "19" else
  if j == 62 then some "20" else
  if j == 63 then some "21" else
  none

def p_1988_XXIV_c1 (j : Nat) : Option String :=
  if j == 0 then some "22" else
  if j == 1 then some "23" else
  if j == 2 then some "24" else
  if j == 3 then some "25" else
  if j == 4 then some "26" else
  if j == 5 then some "26/(1)" else
  if j == 6 then some "26/(2)" else
  if j == 7 then some "27" else
  if j == 8 then some "28" else
  if j == 9 then some "29" else
  if j == 10 then some "30" else
  if j == 11 then some "31" else
  if j == 12 then some "31/(1)" else
  if j == 13 then some "31/(2)" else
  if j == 14 then some "31/(3)" else
  if j == 15 then some "32" else
  if j == 16 then some "33" else
  if j == 17 then some "34" else
  if j == 18 then some "35" else
  if j == 19 then some "36" else
  if j == 20 then some "fejezet:IV Vámszabadterületi társaságok" else
  if j == 21 then some "37" else
  if j == 22 then some "37/(1)" else
  if j == 23 then some "37/(2)" else
  if j == 24 then some "37/(3)" else
  if j == 25 then some "37/A" else
  if j == 26 then some "38" else
  if j == 27 then some "39" else
  if j == 28 then some "39/(1)" else
  if j == 29 then some "39/(2)" else
  if j == 30 then some "40" else
  if j == 31 then some "40/(1)" else
  if j == 32 then some "40/(2)" else
  if j == 33 then some "41" else
  if j == 34 then some "41/(1)" else
  if j == 35 then some "41/(2)" else
  if j == 36 then some "41/(3)" else
  if j == 37 then some "41/(4)" else
  if j == 38 then some "42" else
  if j == 39 then some "43" else
  if j == 40 then some "fejezet:V Záró rendelkezések" else
  if j == 41 then some "44" else
  if j == 42 then some "45" else
  if j == 43 then some "46" else
  if j == 44 then some "46/(1)" else
  if j == 45 then some "46/(2)" else
  if j == 46 then some "46/(3)" else
  if j == 47 then some "47" else
  none

def p_1988_XXIV (i : Nat) : Option String :=
  if i < 64 then p_1988_XXIV_c0 i else p_1988_XXIV_c1 (i - 64)

end HuLaw.Keys
