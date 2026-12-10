import HuLaw.Basic

/-! Provision index for 1936-XIII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1936_XIII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "2" else
  if j == 4 then some "cikk:1" else
  if j == 5 then some "cikk:1/b" else
  if j == 6 then some "cikk:1/(1)" else
  if j == 7 then some "cikk:1/(2)" else
  if j == 8 then some "cikk:1/(3)" else
  if j == 9 then some "cikk:1/(4)" else
  if j == 10 then some "cikk:1/(5)" else
  if j == 11 then some "cikk:2" else
  if j == 12 then some "cikk:3" else
  if j == 13 then some "cikk:3/b" else
  if j == 14 then some "cikk:4" else
  if j == 15 then some "cikk:4/b" else
  if j == 16 then some "cikk:4/c" else
  if j == 17 then some "cikk:4/d" else
  if j == 18 then some "cikk:4/e" else
  if j == 19 then some "cikk:4/f" else
  if j == 20 then some "cikk:4/g" else
  if j == 21 then some "cikk:4/h" else
  if j == 22 then some "cikk:5" else
  if j == 23 then some "cikk:5/b" else
  if j == 24 then some "cikk:5/(1)" else
  if j == 25 then some "cikk:5/(2)" else
  if j == 26 then some "cikk:5/(2)/c" else
  if j == 27 then some "cikk:6" else
  if j == 28 then some "cikk:6/b" else
  if j == 29 then some "cikk:6/c" else
  if j == 30 then some "cikk:7" else
  if j == 31 then some "cikk:7/b" else
  if j == 32 then some "cikk:7/(1)" else
  if j == 33 then some "cikk:7/(2)" else
  if j == 34 then some "cikk:7/(3)" else
  if j == 35 then some "cikk:8" else
  if j == 36 then some "cikk:8/b" else
  if j == 37 then some "cikk:8/c" else
  if j == 38 then some "cikk:8/d" else
  if j == 39 then some "cikk:8/e" else
  if j == 40 then some "cikk:8/f" else
  if j == 41 then some "cikk:8/(1)" else
  if j == 42 then some "cikk:8/(2)" else
  if j == 43 then some "cikk:8/(3)" else
  if j == 44 then some "cikk:8/(3)/g" else
  if j == 45 then some "cikk:8/(3)/h" else
  if j == 46 then some "cikk:9" else
  if j == 47 then some "cikk:9/b" else
  if j == 48 then some "cikk:9/c" else
  if j == 49 then some "cikk:9/d" else
  if j == 50 then some "cikk:10" else
  if j == 51 then some "cikk:11" else
  if j == 52 then some "cikk:11/b" else
  if j == 53 then some "cikk:11/c" else
  if j == 54 then some "cikk:12" else
  if j == 55 then some "cikk:12/b" else
  if j == 56 then some "cikk:13" else
  if j == 57 then some "cikk:14" else
  if j == 58 then some "cikk:15" else
  if j == 59 then some "cikk:16" else
  if j == 60 then some "cikk:17" else
  if j == 61 then some "cikk:17/b" else
  if j == 62 then some "cikk:17/c" else
  if j == 63 then some "cikk:17/d" else
  none

def p_1936_XIII_c1 (j : Nat) : Option String :=
  if j == 0 then some "cikk:18" else
  if j == 1 then some "cikk:18/b" else
  if j == 2 then some "cikk:18/c" else
  none

def p_1936_XIII (i : Nat) : Option String :=
  if i < 64 then p_1936_XIII_c0 i else p_1936_XIII_c1 (i - 64)

end HuLaw.Keys
