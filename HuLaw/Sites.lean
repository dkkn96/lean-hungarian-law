import HuLaw.Basic

namespace HuLaw

/-- Consume the consecutive references whose source site is this key. -/
private def consumeSite (keyAt : Nat → Option String) (pending : List Ref) (i : Nat) : List Ref :=
  pending.dropWhile fun r => keyAt i == some r.site

/-- Check the source side of references emitted in provision order.
Repeated references from one site need only one key. -/
def sitesOk (keyAt : Nat → Option String) (count : Nat) (rs : Array Ref) : Bool :=
  ((List.range count).foldl (consumeSite keyAt) rs.toList).isEmpty

private theorem skipped_or_pending (keyAt : Nat → Option String) (i : Nat) (r : Ref)
    (rs : List Ref) (h : r ∈ rs) :
    keyAt i = some r.site ∨ r ∈ consumeSite keyAt rs i := by
  unfold consumeSite
  induction rs with
  | nil => simp at h
  | cons s rest ih =>
    rw [List.dropWhile_cons]
    split
    next matchKey =>
      rcases List.mem_cons.mp h with eq | mem
      · subst s
        exact Or.inl (beq_iff_eq.mp matchKey)
      · exact ih mem
    next => exact Or.inr h

private theorem consumed_site (keyAt : Nat → Option String) (r : Ref)
    (positions : List Nat) (rs : List Ref) (member : r ∈ rs)
    (done : positions.foldl (consumeSite keyAt) rs = []) :
    ∃ i ∈ positions, keyAt i = some r.site := by
  induction positions generalizing rs with
  | nil =>
    simp at done
    simp [done] at member
  | cons i rest ih =>
    rcases skipped_or_pending keyAt i r rs member with found | pending
    · exact ⟨i, List.mem_cons_self, found⟩
    · obtain ⟨j, hj, found⟩ := ih _ pending done
      exact ⟨j, List.mem_cons_of_mem _ hj, found⟩

/-- Every checked citation names a source key in the supplied lookup. -/
theorem sourceSite_exists (keyAt : Nat → Option String) (count : Nat) (rs : Array Ref)
    (checked : sitesOk keyAt count rs = true) (r : Ref) (member : r ∈ rs) :
    ∃ i < count, keyAt i = some r.site := by
  unfold sitesOk at checked
  obtain ⟨i, hi, key⟩ := consumed_site keyAt r (List.range count) rs.toList
    (Array.mem_toList_iff.mpr member) (List.isEmpty_iff.mp checked)
  exact ⟨i, List.mem_range.mp hi, key⟩

end HuLaw
