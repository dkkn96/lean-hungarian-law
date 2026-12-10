import HuLaw.Basic

/-! Provision index for 1935-XXII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1935_XXII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "2" else
  if j == 4 then some "cikk:1" else
  if j == 5 then some "cikk:1/n:2" else
  if j == 6 then some "cikk:2" else
  if j == 7 then some "cikk:2/a" else
  if j == 8 then some "cikk:2/b" else
  if j == 9 then some "cikk:3" else
  if j == 10 then some "cikk:4" else
  if j == 11 then some "cikk:4/n:2" else
  if j == 12 then some "cikk:4/n:3" else
  if j == 13 then some "cikk:5" else
  if j == 14 then some "cikk:6" else
  if j == 15 then some "cikk:6/n:2" else
  if j == 16 then some "cikk:7" else
  if j == 17 then some "cikk:8" else
  if j == 18 then some "cikk:8/a" else
  if j == 19 then some "cikk:8/b" else
  if j == 20 then some "cikk:8/n:2" else
  if j == 21 then some "cikk:9" else
  if j == 22 then some "3" else
  if j == 23 then some "4" else
  none

def p_1935_XXII (i : Nat) : Option String :=
  p_1935_XXII_c0 i

end HuLaw.Keys
