#!/bin/sh
# Adds the published packages of a commit to an empty project, checks it there, and builds and runs
# the programs of their READMEs.
# consume.sh REPO SHA EMPTY_DIR, where REPO is like https://github.com/you/fork.git
set -eu
repo=$1 sha=$2 dir=$3
blood=${BLOOD:-blood}
case $blood in [0-9]*) blood=blood ;; esac
here=$(cd "$(dirname "$0")/.." && pwd)

# Program number $2 in the README $1: the code blocks with a main function.
program() {
  awk -v want="$2" '
    /^```blood$/ { on = 1; text = ""; main = 0; next }
    /^```$/ && on { on = 0; if (main && ++n == want) printf "%s", text; next }
    on { text = text $0 "\n"; if ($0 ~ /^fn main\(/) main = 1 }' "$1"
}

# Each package without threads, in a project that grants nothing but output, and with them.
for p in physics2 physics3 threads2 threads3; do
  case $p in
    threads*) caps='.Stdio, .Scheduler'; of=physics${p#threads}; readmes="$p/README.md" ;;
    *) caps=.Stdio; of=; readmes="$p/README.md" ;;
  esac
  [ $p != threads2 ] || readmes="$readmes README.md"
  mkdir -p "$dir/$p" && cd "$dir/$p"
  printf 'Package {\n    name: "app"\n    version: "0.1.0"\n    toolchain: "0.0.23"\n    caps: [%s]\n}\n' "$caps" > package.blood
  echo 'fn main() {}' > main.blood
  if [ "$of" ]; then
    "$blood" pkg add "$repo" --rev="$sha" --path="$of"
    "$blood" pkg add "$repo" --rev="$sha" --path="$p" --caps=Scheduler
  else
    "$blood" pkg add "$repo" --rev="$sha" --path="$p"
  fi
  "$blood" pkg add "$repo" --rev="$sha" --path=core --name=physics
  "$blood" pkg add math
  grep -q "$sha" package.blood
  "$blood" check
  echo "ok $p"
  for readme in $readmes; do
    n=1
    while program "$here/$readme" $n > main.blood && [ -s main.blood ]; do
      "$blood" check
      "$blood" build main -o app.exe
      echo "ok $p, program $n of $readme:"
      ./app.exe
      n=$((n + 1))
    done
    [ $n -gt 1 ]
  done
done
