import HuLaw.Basic

/-! Provision index for 2020-CVII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2020_CVII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "fejezet:I ÁLTALÁNOS RENDELKEZÉSEK" else
  if j == 3 then some "fejezet:I ÁLTALÁNOS RENDELKEZÉSEK/alcim:1 Hatály" else
  if j == 4 then some "1" else
  if j == 5 then some "fejezet:I ÁLTALÁNOS RENDELKEZÉSEK/alcim:2 Értelmező rendelkezések" else
  if j == 6 then some "2" else
  if j == 7 then some "2/n:1" else
  if j == 8 then some "2/a" else
  if j == 9 then some "2/b" else
  if j == 10 then some "2/b/ba" else
  if j == 11 then some "2/b/bb" else
  if j == 12 then some "2/n:2" else
  if j == 13 then some "2/n:3" else
  if j == 14 then some "2/n:4" else
  if j == 15 then some "2/n:5" else
  if j == 16 then some "fejezet:I ÁLTALÁNOS RENDELKEZÉSEK/alcim:3 Közös szabályok" else
  if j == 17 then some "3" else
  if j == 18 then some "3/(1)" else
  if j == 19 then some "3/(2)" else
  if j == 20 then some "3/(3)" else
  if j == 21 then some "3/(4)" else
  if j == 22 then some "fejezet:II HITELFELMONDÁSI TILALOM" else
  if j == 23 then some "4" else
  if j == 24 then some "5" else
  if j == 25 then some "5/(1)" else
  if j == 26 then some "5/(2)" else
  if j == 27 then some "5/(3)" else
  if j == 28 then some "5/(4)" else
  if j == 29 then some "fejezet:III AZ EGYES KIEMELT TÁRSADALMI CSOPORTOK HELYZETÉNEK STABILIZÁLÁSÁT SZOLGÁLÓ" else
  if j == 30 then some "6" else
  if j == 31 then some "6/a" else
  if j == 32 then some "6/b" else
  if j == 33 then some "6/c" else
  if j == 34 then some "6/d" else
  if j == 35 then some "7" else
  if j == 36 then some "7/(1)" else
  if j == 37 then some "7/(2)" else
  if j == 38 then some "7/(3)" else
  if j == 39 then some "7/(4)" else
  if j == 40 then some "7/(5)" else
  if j == 41 then some "8" else
  if j == 42 then some "8/(1)" else
  if j == 43 then some "8/(2)" else
  if j == 44 then some "8/(3)" else
  if j == 45 then some "9" else
  if j == 46 then some "9/(1)" else
  if j == 47 then some "9/(2)" else
  if j == 48 then some "9/(3)" else
  if j == 49 then some "9/(4)" else
  if j == 50 then some "10" else
  if j == 51 then some "11" else
  if j == 52 then some "12" else
  if j == 53 then some "12/(1)" else
  if j == 54 then some "12/(2)" else
  if j == 55 then some "12/(3)" else
  if j == 56 then some "12/(4)" else
  if j == 57 then some "13" else
  if j == 58 then some "13/(1)" else
  if j == 59 then some "13/(2)" else
  if j == 60 then some "fejezet:IV A PÉNZÜGYI NEHÉZSÉGGEL KÜZDŐ VÁLLALKOZÁSOK HELYZETÉNEK STABILIZÁLÁSÁT" else
  if j == 61 then some "14" else
  if j == 62 then some "15" else
  if j == 63 then some "15/(1)" else
  none

def p_2020_CVII_c1 (j : Nat) : Option String :=
  if j == 0 then some "15/(2)" else
  if j == 1 then some "16" else
  if j == 2 then some "fejezet:V ZÁRÓ RENDELKEZÉSEK" else
  if j == 3 then some "fejezet:V ZÁRÓ RENDELKEZÉSEK/alcim:4 Felhatalmazó rendelkezés" else
  if j == 4 then some "17" else
  if j == 5 then some "fejezet:V ZÁRÓ RENDELKEZÉSEK/alcim:5 Hatályba léptető rendelkezés" else
  if j == 6 then some "18" else
  if j == 7 then some "fejezet:V ZÁRÓ RENDELKEZÉSEK/alcim:6 Átmeneti rendelkezés" else
  if j == 8 then some "19" else
  none

def p_2020_CVII (i : Nat) : Option String :=
  if i < 64 then p_2020_CVII_c0 i else p_2020_CVII_c1 (i - 64)

end HuLaw.Keys
