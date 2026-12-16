#!/usr/bin/env bash
# Compile + run the prototype test suite (Linux/macOS/CI). Needs JDK 21+.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
rm -rf build && mkdir -p build/classes build/test-classes
javac --release 21 -Xlint:all,-serial -Werror -encoding UTF-8 -d build/classes $(find ../src/main/java src -name '*.java')
javac --release 21 -encoding UTF-8 -cp build/classes -d build/test-classes $(find test -name '*.java')
java -Djava.awt.headless=true -cp build/classes:build/test-classes lmgc.AllTests
jar --create --file build/lmgc.jar --main-class lmgc.App -C build/classes .
echo "Built build/lmgc.jar"
