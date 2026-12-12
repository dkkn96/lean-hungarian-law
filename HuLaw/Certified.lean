import HuLaw.FaultSpec
import HuLaw.Sites

/-!
Relate the generated position checks to a specification that only searches
for names. All assumptions concern the supplied tables of keys. No theorem
here assumes that a citation was extracted or interpreted correctly.
-/

namespace HuLaw

/-- Look for the two names without consulting either saved position. -/
def targetExists (acts : Array String) (keys : String → Array String) (r : Ref) : Bool :=
  acts.contains r.targetAct && (keys r.targetAct).contains r.target

/-- Evidence produced by the per-Act and per-shard checks for one source Act. -/
structure CheckedRefs (acts : Array String) (lookup : String → Nat → Option String)
    (rs faults : Array Ref) : Prop where
  positions : rs.all (actPositionOk acts) = true
  split : unresolvedAt lookup rs = faults
  reasons : faults.all (faultOkAt acts.size lookup) = true

variable {acts : Array String} {lookup : String → Nat → Option String} {rs faults : Array Ref}

/-- A rejected reference names an absent Act or an absent provision. -/
theorem CheckedRefs.absent (ok : CheckedRefs acts lookup rs faults)
    (keys : String → Array String) (r : Ref) (member : r ∈ faults)
    (reads : ∀ i, lookup r.targetAct i = (keys r.targetAct)[i]?) :
    targetExists acts keys r = false := by
  have reason := Array.all_eq_true'.mp ok.reasons r member
  rw [← ok.split, unresolvedAt, Array.mem_filter] at member
  have pos := Array.all_eq_true'.mp ok.positions r member.1
  rcases (checkedFault_iff acts (keys r.targetAct) lookup r reads).mp ⟨pos, reason⟩ with
    ⟨_, missing, _⟩ | ⟨_, _, _, missing⟩ <;> simp [targetExists, missing]

/-- Every occurrence, including repetitions, agrees with a name-only check.
A lookup must read the supplied keys for the cited Acts. A lookup hit at
the missing-Act sentinel must be ruled out independently. -/
theorem CheckedRefs.exact (ok : CheckedRefs acts lookup rs faults)
    (keys : String → Array String)
    (reads : ∀ r ∈ rs, ∀ i, lookup r.targetAct i = (keys r.targetAct)[i]?)
    (empty : ∀ r ∈ rs, r.targetAct ∉ acts → keys r.targetAct = #[]) :
    faults = rs.filter (fun r => !targetExists acts keys r) := by
  apply Array.toList_inj.mp
  rw [← ok.split, unresolvedAt, Array.toList_filter, Array.toList_filter]
  apply List.filter_congr
  intro r hr
  have mem := Array.mem_toList_iff.mp hr
  cases h : refOkAt lookup r with
  | false =>
    have bad : r ∈ faults := by
      rw [← ok.split, unresolvedAt, Array.mem_filter]
      exact ⟨mem, by simp [h]⟩
    rw [ok.absent keys r bad (reads r mem)]
  | true =>
    have pos := Array.all_eq_true'.mp ok.positions r mem
    have target : r.target ∈ keys r.targetAct := by
      unfold refOkAt at h
      rw [reads r mem r.provPos] at h
      exact Array.mem_of_getElem? (beq_iff_eq.mp h)
    have present : r.targetAct ∈ acts := by
      by_cases endPos : r.actPos = acts.size
      · have missing : r.targetAct ∉ acts := by simpa [actPositionOk, endPos] using pos
        rw [empty r mem missing] at target
        simp at target
      · have atPos : acts[r.actPos]? = some r.targetAct := by
          simpa [actPositionOk, endPos] using pos
        exact Array.mem_of_getElem? atPos
    simp [targetExists, present, target]

/-- Each fault is traceable to a recorded provision of the source Act. -/
theorem CheckedRefs.source (ok : CheckedRefs acts lookup rs faults)
    (keyAt : Nat → Option String) (count : Nat) (sites : sitesOk keyAt count rs = true)
    (r : Ref) (member : r ∈ faults) : ∃ i < count, keyAt i = some r.site := by
  rw [← ok.split, unresolvedAt, Array.mem_filter] at member
  exact sourceSite_exists keyAt count rs sites r member.1

end HuLaw
