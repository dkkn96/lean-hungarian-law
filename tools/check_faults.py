"""Generate a small independent fixture and require Lean to reject false or malformed unresolved citations."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import generate as gen
from tools.hu_law import Act, Prov


def act(name):
    year, roman = name.split("-")
    top = Prov("act", "act", "", False, False, "", name)
    provision = Prov("1", "szakasz", "act", False, False, "", "1")
    return Act(name, "", int(year), roman, "", "", "", "", "", [top, provision])


def run(root, *args, rejects=None):
    process = subprocess.run(args, cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if rejects:
        checks = ("native_decide", rejects, "is false")
        if not process.returncode or process.stdout.count("error:") != 1 or not all(s in process.stdout for s in checks):
            raise SystemExit(f"Expected a failed decision for the fault reason, got {process.stdout[:2000]}")
    elif process.returncode:
        raise SystemExit(process.stdout[:2500])


def exercise(root):
    gen.ROOT = root
    (root / "HuLaw").mkdir()
    for name in ("lean-toolchain", "lakefile.toml", "HuLaw/Basic.lean", "HuLaw/Smoke.lean", "HuLaw/Faults.lean",
                 "HuLaw/FaultSpec.lean", "HuLaw/Sites.lean", "HuLaw/Certified.lean"):
        shutil.copyfile(ROOT / name, root / name)
    acts = [act("2098-I"), act("2099-II")]
    references = [
        dict(site="1", targetAct="2099-II", target="1", actPos=1, provPos=1),
        dict(site="1", targetAct="2098-I", target="2", actPos=0, provPos=2),
        dict(site="1", targetAct="2097-III", target="1", actPos=2, provPos=0),
    ]
    rows = [dict(act=acts[0], refs=references, faults=references[1:]), dict(act=acts[1], refs=[], faults=[])]
    gen.write_lean(acts, rows)
    run(root, "lake", "build", "HuLaw.Smoke", "+HuLaw.Gen.S000")
    shard = root / "HuLaw/Gen/S000.lean"
    source = shard.read_text()
    print("PASS generated fixture with hit, missing provision, missing Act, empty source")
    # Always change both arrays. The existing unresolved-array equality and
    # Act position proof should still pass, isolating the new predicate.
    changes = [
        ("present key reported missing", 'target := "2", actPos := 0', 'target := "1", actPos := 0'),
        ("in-bounds mismatch", "actPos := 0, provPos := 2", "actPos := 0, provPos := 1"),
        ("oversized provision sentinel", "actPos := 0, provPos := 2", "actPos := 0, provPos := 3"),
        ("absent Act with nonzero provision", "actPos := 2, provPos := 0", "actPos := 2, provPos := 1"),
        ("known Act with an absent-Act sentinel", 'targetAct := "2097-III", target := "1", actPos := 2, provPos := 0',
         'targetAct := "2099-II", target := "999", actPos := 1, provPos := 0'),
    ]
    for reason, before, after in changes:
        if source.count(before) != 2:
            raise SystemExit(f"Unexpected occurrence count for {reason}")
        shard.write_text(source.replace(before, after))
        run(root, "lake", "env", "lean", str(shard), rejects="faultOkAt")
        print(f"PASS rejected {reason}")
    for reason, before, after, count in (
        ("bad site on hit", 'site := "1", targetAct := "2099-II"', 'site := "8", targetAct := "2099-II"', 1),
        ("bad site on miss", 'site := "1", targetAct := "2098-I"', 'site := "8", targetAct := "2098-I"', 2),
        ("out-of-order site", 'site := "1", targetAct := "2097-III"', 'site := "act", targetAct := "2097-III"', 2),
    ):
        if source.count(before) != count:
            raise SystemExit(f"Unexpected occurrence count for {reason}")
        shard.write_text(source.replace(before, after))
        run(root, "lake", "env", "lean", str(shard), rejects="sitesOk")
        print(f"PASS rejected {reason}")
    shard.write_text(source)
    run(root, "lake", "env", "lean", str(shard))
    print("PASS original fixture rechecked")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="hulaw-faults-") as work:
        exercise(Path(work))
