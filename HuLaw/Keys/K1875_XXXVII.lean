import HuLaw.Basic

/-! Provision index for 1875-XXXVII. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1875_XXXVII_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "resz:2 Kereskedelmi ügyletek" else
  if j == 2 then some "resz:2 Kereskedelmi ügyletek/cim:I Kereskedelmi ügyletek általában" else
  if j == 3 then some "291" else
  if j == 4 then some "291/n:1" else
  if j == 5 then some "291/n:2" else
  if j == 6 then some "292" else
  if j == 7 then some "293" else
  if j == 8 then some "294" else
  if j == 9 then some "295" else
  if j == 10 then some "296" else
  if j == 11 then some "297" else
  if j == 12 then some "298" else
  if j == 13 then some "resz:2 Kereskedelmi ügyletek/part:299-433. §" else
  if j == 14 then some "resz:2 Kereskedelmi ügyletek/part:299-433. §/cim:VI Közraktári ügylet" else
  if j == 15 then some "resz:2 Kereskedelmi ügyletek/part:434-452. §" else
  if j == 16 then some "resz:2 Kereskedelmi ügyletek/part:453-566. §" else
  none

def p_1875_XXXVII (i : Nat) : Option String :=
  p_1875_XXXVII_c0 i

end HuLaw.Keys
