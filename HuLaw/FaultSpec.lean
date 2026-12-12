import HuLaw.Faults

namespace HuLaw

/-- A known Act must have a first missing position and a contiguous prefix
of keys that all differ from the requested one. -/
theorem faultOkAt_known_iff (n : Nat) (lookup : String → Nat → Option String)
    (r : Ref) (h : r.actPos ≠ n) :
    faultOkAt n lookup r = true ↔
      r.provPos ≠ 0 ∧ lookup r.targetAct r.provPos = none ∧
        ∀ i < r.provPos, ∃ k, lookup r.targetAct i = some k ∧ k ≠ r.target := by
  simp [faultOkAt, h, List.all_eq_true, List.mem_range, and_assoc]
  intro _ _
  apply forall_congr'
  intro i
  cases lookup r.targetAct i <;> simp

/-- For an indexed array this check is equivalent to using its exact size
as the sentinel and citing a name absent from the whole array. -/
theorem faultOkAt_array_iff (n : Nat) (lookup : String → Nat → Option String)
    (r : Ref) (keys : Array String) (reads : ∀ i, lookup r.targetAct i = keys[i]?) :
    faultOkAt n lookup r = true ↔
      if r.actPos = n then r.provPos = 0 ∧ keys.size = 0
      else keys.size ≠ 0 ∧ r.provPos = keys.size ∧ r.target ∉ keys := by
  split
  next h => simp [faultOkAt, h, reads]
  next h =>
    rw [faultOkAt_known_iff n lookup r h]
    simp only [reads, Array.getElem?_eq_none_iff]
    constructor
    · rintro ⟨nonzero, lower, prefixKeys⟩
      have size : r.provPos = keys.size := by
        apply Nat.le_antisymm _ lower
        apply Nat.le_of_not_gt
        intro tooLarge
        obtain ⟨k, present, _⟩ := prefixKeys keys.size tooLarge
        simp at present
      refine ⟨size ▸ nonzero, size, ?_⟩
      intro member
      obtain ⟨i, hi, equal⟩ := Array.mem_iff_getElem.mp member
      obtain ⟨k, present, different⟩ := prefixKeys i (by rwa [size])
      rw [Array.getElem?_eq_getElem hi, equal] at present
      exact different (Option.some.inj present).symm
    · rintro ⟨nonempty, size, absent⟩
      refine ⟨by rwa [size], Nat.le_of_eq size.symm, ?_⟩
      intro i hi
      rw [size] at hi
      refine ⟨keys[i], Array.getElem?_eq_getElem hi, ?_⟩
      intro equal
      exact absent (Array.mem_iff_getElem.mpr ⟨i, hi, equal⟩)

/-- Combine the two checks to distinguish an absent Act from a missing
provision in a known Act. The lookup assumption relates the executable
function to a finite array for the cited Act only. -/
theorem checkedFault_iff (acts keys : Array String) (lookup : String → Nat → Option String)
    (r : Ref) (reads : ∀ i, lookup r.targetAct i = keys[i]?) :
    (actPositionOk acts r = true ∧ faultOkAt acts.size lookup r = true) ↔
      (r.actPos = acts.size ∧ r.targetAct ∉ acts ∧ r.provPos = 0 ∧ keys.size = 0) ∨
      (acts[r.actPos]? = some r.targetAct ∧ keys.size ≠ 0 ∧
        r.provPos = keys.size ∧ r.target ∉ keys) := by
  rw [faultOkAt_array_iff acts.size lookup r keys reads]
  by_cases h : r.actPos = acts.size
  · simp [actPositionOk, h]
  · simp [actPositionOk, h]

end HuLaw
