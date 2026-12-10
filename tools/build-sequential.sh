#!/bin/sh
# One Lean process at a time. A parallel build of every shard loads
# more of the statute book than this machine keeps for one process.
set -e
cd "$(dirname "$0")/.."
export PATH="${HOME}/.elan/bin:${PATH}"
lake build HuLaw.Basic HuLaw.Smoke
for f in HuLaw/Keys/K*.lean; do
  mod=$(echo "$f" | sed 's|/|.|g; s|\.lean||')
  echo "BUILD $mod"
  lake build "+$mod"
done
for f in HuLaw/Gen/S*.lean; do
  mod=$(echo "$f" | sed 's|/|.|g; s|\.lean||')
  echo "BUILD $mod"
  lake build "+$mod"
done
lake build
echo "lake build ok"
