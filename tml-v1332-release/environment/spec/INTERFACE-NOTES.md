# tomland 1.3.0.0 -> 1.3.3.3: what our tests call

`RELEASE-NOTES.md` is the changelog of 1.3.1.0, 1.3.2.0, 1.3.3.0, 1.3.3.1, 1.3.3.2 and 1.3.3.3 (the repository's own `CHANGELOG.md` ends at 1.3.0.0). `api-additions.hs` lists the type signatures and
type declarations (with their Haddock comments) that were added or changed in `src/` between 1.3.0.0 and 1.3.3.3, per module. The repository's README and Haddocks describe 1.3.0.0.

## Layout and build

- Same package (`tomland`) and module layout. Our checks replace `test/` with our copy of the 1.3.3.3 test suite (hspec + hedgehog; golden files in `test/golden`, TOML examples in `test/examples`) and replace the
  whole `tomland.cabal` with the one of the 1.3.3.3 release (see "Cabal file used by the checks" below): your library sources in `src/` must
  provide what the tests import, but your edits to `tomland.cabal` itself are not used. The build uses GHC 9.2.8 and cabal with the cached Hackage packages (hspec, hspec-hedgehog, hedgehog, hspec-golden, megaparsec, validation-selective, ...);
  upper bounds of the `tomland` package are ignored (`allow-newer`), there is no network.
- A top-level definition or example of our test code that does not compile against your library is cut out and its examples count as failed; a library that does not build scores 0.
- Pretty printing changes (sorted keys by default in 1.3.3.0, one-line / multi-line arrays in 1.3.2.0) are checked against golden files, so the exact text of the printer output matters: follow the changelog and the
  documentation comments in `api-additions.hs`.

## Cabal file used by the checks

The package description of the target release (library stanza with the cached dependency versions, flags and the test-suite stanza) replaces your `tomland.cabal` when the tests are built; modules it lists as library modules for
which your `src/` has no source file are skipped, and source modules of your `src/` that it does not list are added to `other-modules`. So the module names and the package layout (`src/Toml/...`) must be those of the changelog and of
`api-additions.hs`, while dependency and `exposed-modules` edits in your own `tomland.cabal` have no effect on the result.

## Exact behaviour our tests check (not spelled out in the changelog)

- **`hardcoded` / `_Hardcoded` error text.** When the decoded value differs from the hardcoded one, the error is an `ArbitraryError` with the text
  `Value '<show of the decoded value>' doesn't align with the hardcoded value '<show of the hardcoded value>'` (both rendered with `show`).
  Example: `decode (Toml.hardcoded "bar" Toml._Text "foo") "foo = \"baz\""` gives
  `Left [BiMapError "foo" (ArbitraryError "Value '\"baz\"' doesn't align with the hardcoded value '\"bar\"'")]`.
- **Sorting.** From 1.3.3.0 the printer always sorts: with `printOptionsSorting = Nothing`, keys and tables are printed in ascending `Key` order
  (as with `Just compare`), not in hash-map order. The shipped golden files `test/golden/pretty_unformatted.golden` and
  `pretty_indented_only.golden` still show the old unsorted order; ours are sorted.
- **Multi-line arrays** (`printOptionsLines = MultiLine`): the key line is `key = ` (with the usual `" = "`, so a trailing space), then
  `[ v1`, `, v2`, ..., `]` each on its own line, each indented by exactly `printOptionsIndent` spaces. With `defaultOptions`:
  `list = ` / `  [ "one"` / `  , "two"` / `  ]`.
- **Leading zeros.** `integerP` (and so the TOML parser) now fails on a decimal integer with a leading zero followed by more digits:
  `0123`, `00123`, `-023`, `-0023` are parse errors (1.3.0.0 read `0` and stopped). The shipped test
  `does not parse numbers with leading zeros` in `test/Test/Toml/Parser/Integer.hs` that expects `0` is outdated; ours expects a failure.
