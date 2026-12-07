Graded 0.0 (build failed) - genuine model result, kept as is.
Cause: the agent changed the src/builtin.inc rule in Makefile.am to the jq 1.8 form (od -> octal byte list)
but left src/builtin.c including it as a string literal, so builtin.c:1843 fails with "invalid initializer"
and ./jq is never built. See verifier/build.log.
The other two attempts of this job compiled (0.0622 and 0.0, scores recovered from verifier/score.json).
