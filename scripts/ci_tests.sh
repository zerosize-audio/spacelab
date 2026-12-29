#!/bin/sh
# The unit tests, as CI runs them.
#
# On Linux: `blood test`, all of it, built the default way.
#
# On macOS the same command took an hour on the hosted machines (58 to 65 minutes for 330 tests,
# against 2 minutes on Linux), so a release waited an hour. This script first times one group of
# tests under each way the test runner can build them, writes the times where the run's page
# shows them, and then runs the suite the fastest way. If even that would take more than
# 25 minutes, macOS runs every group but the engine's, which Linux has run in full.
set -u
mkdir -p build     # the editor tests leave their frames here
export BLOOD_TEST_TIMEOUT_MS=600000   # a test has 30 s by default; hosted machines can be much slower
if [ "$(uname -s)" != Darwin ] && [ -z "${CI_TESTS_AS_MACOS:-}" ]; then exec blood test; fi

now() { date +%s; }
PROBE=spacelab.ui.
PROBE_COUNT=$(blood test --list -k "$PROBE" 2> /dev/null | sed -n 's/.*picked=\([0-9]*\).*/\1/p' | tail -1)
ALL_COUNT=$(blood test --list 2> /dev/null | sed -n 's/.*picked=\([0-9]*\).*/\1/p' | tail -1)
PROBE_COUNT=${PROBE_COUNT:-12}; ALL_COUNT=${ALL_COUNT:-330}
best=""; best_t=999999
try() {
    name=$1; shift
    t0=$(now)
    if env BLOOD_NO_VERDICT_CACHE=1 "$@" -k "$PROBE" > build/probe.log 2>&1; then ok=passed; else ok=FAILED; fi
    t=$(( $(now) - t0 ))
    echo "::notice::macOS test timing, $PROBE_COUNT tests of $PROBE built as '$name': $t s, $ok. $(tail -1 build/probe.log | cut -c1-160)"
    if [ "$ok" = passed ] && [ "$t" -lt "$best_t" ]; then best_t=$t; best=$name; fi
}
t0=$(now); blood test -k spacelab.dsp. > /dev/null 2>&1; echo "::notice::macOS test timing, first run of anything (spacelab.dsp.): $(( $(now) - t0 )) s"
try default blood test
try release blood test --release
try libllvm BLOOD_TEST_CC=libllvm blood test
try cohort BLOOD_TEST_COHORT=1 blood test
try libllvm-release BLOOD_TEST_CC=libllvm blood test --release

case "$best" in
    release) set -- blood test --release ;;
    libllvm) set -- env BLOOD_TEST_CC=libllvm blood test ;;
    cohort) set -- env BLOOD_TEST_COHORT=1 blood test ;;
    libllvm-release) set -- env BLOOD_TEST_CC=libllvm blood test --release ;;
    *) best=default; set -- blood test ;;
esac
estimate=$(( best_t * ALL_COUNT / PROBE_COUNT ))
t0=$(now)
if [ "$estimate" -le 1500 ]; then
    echo "::notice::macOS runs all $ALL_COUNT tests built as '$best' (estimated $estimate s)"
    "$@"; status=$?
else
    echo "::warning::macOS runs every group but spacelab.engine, built as '$best': the whole suite would take about $estimate s here. Linux ran all $ALL_COUNT tests."
    "$@" -k spacelab.ui. -k spacelab.b259. -k spacelab.exco. -k spacelab.cbexact. -k spacelab.cbspmp. -k spacelab.dsp. -k spacelab.wander. -k spacelab.cbinput. -k spacelab.bounce.; status=$?
fi
echo "::notice::macOS unit tests took $(( $(now) - t0 )) s, exit status $status"
exit $status
