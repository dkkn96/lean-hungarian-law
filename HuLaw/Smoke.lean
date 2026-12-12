import HuLaw.Basic
import HuLaw.Certified

/-!
Hand-written check that the resolver accepts a real index and rejects
an index past the end. Not part of the statute book.
-/

namespace HuLaw.Smoke

def actKeys : Array String := #["2013-V", "AT"]

def lookup (act : String) : Array String :=
  match act with
  | "2013-V" => #["act", "6:519", "6:519/(1)"]
  | "AT" => #["act", "cikk:IX", "cikk:IX/(1)"]
  | _ => #[]

def refs : Array Ref := #[
  { site := "1", targetAct := "2013-V", target := "6:519", actPos := 0, provPos := 1 },
  { site := "1", targetAct := "AT", target := "cikk:IX/(1)", actPos := 1, provPos := 2 },
  { site := "2", targetAct := "2013-V", target := "9:999", actPos := 0, provPos := 3 }
]

theorem resolved_split :
    unresolved actKeys lookup refs =
      #[{ site := "2", targetAct := "2013-V", target := "9:999", actPos := 0, provPos := 3 }] := by
  decide

theorem hit_count :
    (refs.filter fun r => refOk actKeys lookup r).size = 2 := by
  decide

theorem positions_include_missing_provisions :
    refs.all (actPositionOk actKeys) = true := by
  decide

-- A lookup by name can still succeed when the stored Act position is stale.
private def stale : Ref := { refs[0]'(by decide) with actPos := 1 }

theorem wrong_act_position :
    refOkAt (fun act i => (lookup act)[i]?) stale = true ∧
    actPositionOk actKeys stale = false := by
  decide

private def missing : Ref :=
  { site := "3", targetAct := "2099-X", target := "4", actPos := 2, provPos := 0 }

theorem missing_act_sentinel :
    actPositionOk actKeys missing = true ∧
    actPositionOk actKeys { missing with actPos := 3 } = false ∧
    actPositionOk actKeys { missing with targetAct := "AT" } = false := by
  decide

private def atPosition (act : String) (i : Nat) : Option String := (lookup act)[i]?

private def miss : Ref := refs[2]'(by decide)

theorem fault_sentinels :
    faultOkAt actKeys.size atPosition miss = true ∧
    faultOkAt actKeys.size atPosition missing = true ∧
    faultOkAt actKeys.size atPosition { missing with provPos := 1 } = false ∧
    faultOkAt actKeys.size atPosition { miss with provPos := 0 } = false ∧
    faultOkAt actKeys.size atPosition { miss with provPos := 2 } = false ∧
    faultOkAt actKeys.size atPosition { miss with provPos := 4 } = false := by
  decide

-- A reference to a real key can pass the previous comparison if both arrays
-- have the same incorrect out-of-bounds index.
private def falseMiss : Ref := { miss with target := "6:519" }

theorem present_key_marked_missing :
    unresolvedAt atPosition #[falseMiss] = #[falseMiss] ∧
    faultOkAt actKeys.size atPosition falseMiss = false := by
  decide

theorem internal_gap_in_lookup :
    faultOkAt actKeys.size (fun act i => if i == 1 then none else atPosition act i) miss = false := by
  decide

private def hostKey (i : Nat) : Option String := #["act", "1", "1/A", "2"][i]?

theorem source_sites :
    sitesOk hostKey 4 refs = true ∧
    sitesOk hostKey 0 #[] = true ∧
    sitesOk hostKey 3 refs = false ∧
    sitesOk hostKey 4 #[{ miss with site := "3" }] = false ∧
    sitesOk hostKey 4 #[miss, stale] = false := by
  decide

-- A missing provision occurs twice and an absent Act occurs once.
private def repeated : Array Ref := refs ++ #[miss, missing]
private def rejected : Array Ref := #[miss, miss, missing]

private theorem checks : CheckedRefs actKeys atPosition repeated rejected :=
  ⟨by decide, by decide, by decide⟩

theorem rejected_by_name :
    rejected = repeated.filter (fun r => !targetExists actKeys lookup r) := by
  apply checks.exact lookup
  · intro _ _ _
    rfl
  · intro r _ absent
    unfold lookup
    split <;> simp_all [actKeys]

theorem fault_has_site :
    ∃ i < 5, #["act", "1", "1/A", "2", "3"][i]? = some missing.site :=
  checks.source (fun i => #["act", "1", "1/A", "2", "3"][i]?) 5 (by decide)
    missing (by decide)

-- A nonempty lookup for an absent Act violates the domain hypothesis of
-- CheckedRefs.exact, even with correct positions and no stored faults.
private def inconsistent (_ : String) : Array String := #["4"]

theorem missing_act_with_spurious_hit :
    CheckedRefs actKeys (fun a i => (inconsistent a)[i]?) #[missing] #[] ∧
    targetExists actKeys inconsistent missing = false :=
  ⟨⟨by decide, by decide, by decide⟩, by decide⟩

end HuLaw.Smoke
