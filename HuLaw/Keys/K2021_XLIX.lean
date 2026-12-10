import HuLaw.Basic

/-! Provision index for 2021-XLIX. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_2021_XLIX_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "fejezet:I ÁLTALÁNOS RENDELKEZÉSEK" else
  if j == 3 then some "fejezet:I ÁLTALÁNOS RENDELKEZÉSEK/alcim:1 A közélet befolyásolására alkalmas tevékenységet végző civil szervezetek" else
  if j == 4 then some "1" else
  if j == 5 then some "1/(1)" else
  if j == 6 then some "1/(2)" else
  if j == 7 then some "1/(2)/a" else
  if j == 8 then some "1/(2)/b" else
  if j == 9 then some "1/(2)/c" else
  if j == 10 then some "1/(2)/d" else
  if j == 11 then some "2" else
  if j == 12 then some "fejezet:II ZÁRÓ RENDELKEZÉSEK" else
  if j == 13 then some "fejezet:II ZÁRÓ RENDELKEZÉSEK/alcim:2 Hatályba léptető rendelkezés" else
  if j == 14 then some "3" else
  if j == 15 then some "fejezet:II ZÁRÓ RENDELKEZÉSEK/alcim:3 Az Alaptörvény sarkalatosságra vonatkozó követelményének való megfelelés" else
  if j == 16 then some "4" else
  if j == 17 then some "fejezet:II ZÁRÓ RENDELKEZÉSEK/alcim:4 Módosító és hatályon kívül helyező rendelkezések" else
  if j == 18 then some "5" else
  if j == 19 then some "6" else
  if j == 20 then some "7" else
  if j == 21 then some "8" else
  if j == 22 then some "9" else
  none

def p_2021_XLIX (i : Nat) : Option String :=
  p_2021_XLIX_c0 i

end HuLaw.Keys
