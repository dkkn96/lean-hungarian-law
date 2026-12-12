import HuLaw.Basic

/-!
Check the reason for an unresolved citation in the generated lookup.
Each present Act has an entry at position zero, the Act itself. A missing
provision is represented by the first position after its contiguous keys.
-/

namespace HuLaw

/-- Check the sentinel and rule out the named key at every earlier position.
The companion Act position proof checks membership of the target Act. -/
def faultOkAt (actCount : Nat) (lookup : String → Nat → Option String) (r : Ref) : Bool :=
  let keyAt := lookup r.targetAct
  if r.actPos == actCount then
    r.provPos == 0 && (keyAt 0).isNone
  else
    r.provPos != 0 && (keyAt r.provPos).isNone &&
      (List.range r.provPos).all fun i =>
        match keyAt i with
        | none => false
        | some key => key != r.target

end HuLaw
