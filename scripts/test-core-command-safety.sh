#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$(mktemp -d "${TMPDIR:-/tmp}/core-command-safety-tests.XXXXXX")"
trap 'rm -rf "$OUT"' EXIT
mapfile -d '' SOURCES < <(find "$ROOT/src/main/java" "$ROOT/src/test/java" -type f -name '*.java' -print0)
if (("${#SOURCES[@]}" == 0)); then
  echo "No Java sources found" >&2
  exit 2
fi
javac -Xlint:all -Werror -d "$OUT" "${SOURCES[@]}"
java -ea -cp "$OUT" domain.command.StopTargetValidatorTest
java -ea -cp "$OUT" domain.command.AuthorizationGrantValidatorTest
java -ea -cp "$OUT" domain.command.CommandAdmissionQueueTest
java -ea -cp "$OUT" domain.adapter.CommandAdapterContractTest
java -ea -cp "$OUT" domain.command.CommandAdmissionServiceTest
java -ea -cp "$OUT" domain.command.CommandDispatchGateTest
java -ea -cp "$OUT" domain.command.SessionUncertaintyLatchTest
java -ea -cp "$OUT" domain.command.SessionRecoveryCoordinatorTest
