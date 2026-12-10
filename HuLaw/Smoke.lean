import HuLaw.Basic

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

end HuLaw.Smoke
