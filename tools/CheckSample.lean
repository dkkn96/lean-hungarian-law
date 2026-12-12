import HuLaw.Certified
import HuLaw.Gen.S000

/-!
Run after building the first generated shard. Recheck one real Act with
kernel reduction, including all out-of-range indices of the provision
lookup. This file is intentionally separate from the small default build.
-/

namespace HuLaw.CheckSample

open HuLaw.Gen HuLaw.Keys

set_option maxHeartbeats 4000000
set_option maxRecDepth 8192

-- Fixed list of modeled identifiers for Act 1872-XXVII on the pinned snapshot.
private def ids : Array String :=
  #["act", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
    "11", "12", "13", "14", "15", "16", "17", "18", "19", "20",
    "21", "22", "23", "23/a", "23/b", "24", "24/a", "24/b",
    "25", "26", "27", "28", "29", "29/a", "29/b", "30", "30/a",
    "30/b", "31", "32", "33"]

private def keys (act : String) : Array String :=
  if act == "1872-XXVII" then ids else #[]

private theorem reads (i : Nat) : p_1872_XXVII i = ids[i]? := by
  by_cases small : i < 42
  · have all : ∀ j : Fin 42, p_1872_XXVII j.val = ids[j.val]? := by decide
    exact all ⟨i, small⟩
  · have outside : ids[i]? = none := by
      apply Array.getElem?_eq_none_iff.mpr
      exact Nat.le_of_not_gt small
    rw [outside]
    have past (j : Nat) (hj : j < 42) : (i == j) = false := by
      exact beq_eq_false_iff_ne.mpr (by omega)
    simp (disch := decide) only [p_1872_XXVII, p_1872_XXVII_c0, past,
      Bool.false_eq_true, if_false]

-- Reduce only the first catalog chunk. No need to evaluate the
-- concatenation of the remaining 1,984 names in the kernel.
private theorem keepFirst {xs ys : Array String} (h : xs[1]? = some "1872-XXVII") :
    (xs ++ ys)[1]? = some "1872-XXVII" := by
  obtain ⟨lt, _⟩ := Array.getElem?_eq_some_iff.mp h
  rw [Array.getElem?_append_left lt, h]

private theorem atOne : Index.actKeys[1]? = some "1872-XXVII" := by
  unfold Index.actKeys Index.actKeys_g0_0
  repeat apply keepFirst
  decide

private theorem notEnd : 1 ≠ Index.actKeys.size := by
  obtain ⟨lt, _⟩ := Array.getElem?_eq_some_iff.mp atOne
  exact Nat.ne_of_lt lt

private theorem localOnly (r : Ref) (hr : r ∈ refs_a_1872_XXVII) :
    r.targetAct = "1872-XXVII" ∧ r.actPos = 1 := by
  have check : refs_a_1872_XXVII.all (fun r =>
      r.targetAct == "1872-XXVII" && r.actPos == 1) = true := by decide
  simpa using Array.all_eq_true'.mp check r hr

private theorem checks : CheckedRefs Index.actKeys lookup_a_1872_XXVII
    refs_a_1872_XXVII faults_a_1872_XXVII := by
  have split : unresolvedAt lookup_a_1872_XXVII refs_a_1872_XXVII =
      faults_a_1872_XXVII := by decide
  refine ⟨?_, split, ?_⟩
  · apply Array.all_eq_true'.mpr
    intro r hr
    obtain ⟨name, pos⟩ := localOnly r hr
    simp only [actPositionOk, name, pos, atOne, beq_eq_false_iff_ne.mpr notEnd]
    decide
  · have small : faults_a_1872_XXVII.all (faultOkAt 2 lookup_a_1872_XXVII) = true := by
      decide
    apply Array.all_eq_true'.mpr
    intro r hr
    have old := Array.all_eq_true'.mp small r hr
    rw [← split, unresolvedAt, Array.mem_filter] at hr
    have pos := (localOnly r hr.1).2
    rw [faultOkAt_known_iff _ _ _ (by rw [pos]; exact notEnd)]
    exact (faultOkAt_known_iff _ _ _ (by rw [pos]; decide)).mp old

theorem exact_faults :
    faults_a_1872_XXVII = refs_a_1872_XXVII.filter
      (fun r => !targetExists Index.actKeys keys r) := by
  apply checks.exact keys
  · intro r hr i
    rw [(localOnly r hr).1]
    exact reads i
  · intro r hr absent
    apply False.elim
    apply absent
    rw [(localOnly r hr).1]
    exact Array.mem_of_getElem? atOne

theorem source_of_each_fault (r : Ref) (hr : r ∈ faults_a_1872_XXVII) :
    ∃ i < 42, p_1872_XXVII i = some r.site :=
  checks.source p_1872_XXVII 42 (by decide) r hr

theorem row_counts :
    refs_a_1872_XXVII.size = 13 ∧ faults_a_1872_XXVII.size = 4 := by
  decide

theorem missing_identifiers :
    faults_a_1872_XXVII.map (·.target) = #["68", "38", "9/b", "11/b"] := by
  decide

#print axioms row_counts
#print axioms exact_faults
#print axioms source_of_each_fault
#print axioms missing_identifiers

end HuLaw.CheckSample
