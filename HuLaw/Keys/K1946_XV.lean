import HuLaw.Basic

/-! Provision index for 1946-XV. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1946_XV_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "1" else
  if j == 3 then some "2" else
  if j == 4 then some "cikk:I" else
  if j == 5 then some "cikk:II" else
  if j == 6 then some "cikk:III" else
  if j == 7 then some "cikk:IV" else
  if j == 8 then some "cikk:V" else
  if j == 9 then some "cikk:VI" else
  if j == 10 then some "cikk:VII" else
  if j == 11 then some "cikk:VIII" else
  if j == 12 then some "cikk:IX" else
  if j == 13 then some "cikk:X" else
  if j == 14 then some "cikk:XI" else
  if j == 15 then some "cikk:XII" else
  if j == 16 then some "cikk:XIII" else
  if j == 17 then some "cikk:XIV" else
  if j == 18 then some "cikk:XIV/n:1" else
  if j == 19 then some "cikk:XIV/n:2" else
  if j == 20 then some "cikk:XIV/n:3" else
  if j == 21 then some "3" else
  none

def p_1946_XV (i : Nat) : Option String :=
  p_1946_XV_c0 i

end HuLaw.Keys
