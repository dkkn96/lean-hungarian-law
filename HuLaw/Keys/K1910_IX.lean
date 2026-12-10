import HuLaw.Basic

/-! Provision index for 1910-IX. Generated. -/
set_option maxHeartbeats 0

namespace HuLaw.Keys

def p_1910_IX_c0 (j : Nat) : Option String :=
  if j == 0 then some "act" else
  if j == 1 then some "preambulum" else
  if j == 2 then some "preambulum/n:1" else
  if j == 3 then some "preambulum/n:2" else
  if j == 4 then some "preambulum/n:3" else
  if j == 5 then some "preambulum/n:4" else
  if j == 6 then some "preambulum/n:5" else
  if j == 7 then some "preambulum/n:6" else
  if j == 8 then some "preambulum/n:7" else
  if j == 9 then some "preambulum/n:8" else
  if j == 10 then some "preambulum/n:9" else
  if j == 11 then some "preambulum/n:10" else
  if j == 12 then some "preambulum/n:11" else
  if j == 13 then some "preambulum/n:12" else
  if j == 14 then some "preambulum/n:13" else
  if j == 15 then some "preambulum/n:14" else
  if j == 16 then some "preambulum/n:15" else
  if j == 17 then some "preambulum/n:16" else
  none

def p_1910_IX (i : Nat) : Option String :=
  p_1910_IX_c0 i

end HuLaw.Keys
