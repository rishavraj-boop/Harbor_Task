

# [v0.59.0] - 2026-10-26

Two Comrak releases in one day? You must be lucky!

New APIs:

* Add `wikilinks_ignore_embeds`, to disable parsing embed-type wikilinks. (by @kivikakk in https://github.com/kivikakk/comrak/pull/887)


Diff: https://github.com/kivikakk/comrak/compare/v0.58.0...v0.59.0


# [v0.58.0] - 2026-10-25

Thanks to @richardguenther for reporting a quadratic case in the HTML table cell
renderer.  Updating is advised if you deal with user-controlled input.

Security:

* Fix quadratic case in HTML table cell rendering. (by @kivikakk in https://github.com/kivikakk/comrak/pull/884)

New APIs:

* Support Obsidian callouts, with the `ofm_callouts` extension. (by @szdytom in https://github.com/kivikakk/comrak/pull/878)
* Let callers stop a parse with a cancel callback. (by @ericmj in https://github.com/kivikakk/comrak/pull/883)

Documentation:

* Add `@jeremy-code/comrak-wasm` to README.md. (by @jeremy-code in https://github.com/kivikakk/comrak/pull/882)


## New Contributors

* @jeremy-code made their first contribution in https://github.com/kivikakk/comrak/pull/882
* @ericmj made their first contribution in https://github.com/kivikakk/comrak/pull/883


Diff: https://github.com/kivikakk/comrak/compare/v0.57.0...v0.58.0


# [v0.57.0] - 2026-10-21

New APIs:
* Support wikilink embeds. (by @szdytom in https://github.com/kivikakk/comrak/pull/874)
* Support OFM `%%` comment syntax, with the `ofm_comments` extension. (by @szdytom in https://github.com/kivikakk/comrak/pull/876)

Dependency updates:
* Bump toml from 1.1.2+spec-1.1.0 to 1.1.3+spec-1.1.0. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/871)
* Bump time from 0.3.45 to 0.3.55. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/872)
* Bump clap from 4.6.1 to 4.6.3. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/877)


Diff: https://github.com/kivikakk/comrak/compare/v0.56.0...v0.57.0


# [v0.56.0] - 2026-10-06

The headline announcement: Comrak's MSRV has been bumped to **1.89**.  I really don't like bumping it, but not doing so limits our ongoing access to the developing Rust ecosystem.  Thanks for your understanding!

There's also been quite a few pathological edge-cases solved in this release; updating is recommended.

Security:

* Fix non-functional table row counter. (by @kivikakk in https://github.com/kivikakk/comrak/pull/848)
* Fix pathological emphasis. (by @kivikakk in https://github.com/kivikakk/comrak/pull/851)
* Fix pathological relaxed autolink scan. (by @kivikakk in https://github.com/kivikakk/comrak/pull/852)
* Fix pathological footnote parse. (by @kivikakk in https://github.com/kivikakk/comrak/pull/858)
* Fix description list quadratic case. (by @kivikakk in https://github.com/kivikakk/comrak/pull/859)
* Remove quadratic case in Anchorizer. (by @kivikakk in https://github.com/kivikakk/comrak/pull/860)

Parser changes:

* We addressed a trio of autolink parser differences from cmark-gfm. (by @kivikakk in https://github.com/kivikakk/comrak/pull/843 and https://github.com/kivikakk/comrak/pull/844)

Changed APIs:

* The `tagfilter` extension has been **removed**, as I warned in the last release. It's bad. Don't use it. (by @kivikakk in https://github.com/kivikakk/comrak/pull/845)

Bug fixes:

* Measure fenced block offset in columns, not bytes. (by @szdytom in https://github.com/kivikakk/comrak/pull/836)
* Fix multiline inline source positions. (by @szdytom in https://github.com/kivikakk/comrak/pull/855)
* Count lone carriage returns in front matter source positions. (by @szdytom in https://github.com/kivikakk/comrak/pull/861)
* Fix table row source positions for differing indents. (by @szdytom in https://github.com/kivikakk/comrak/pull/862)
* Fix indented code block source positions after trailing blanks. (by @szdytom in https://github.com/kivikakk/comrak/pull/863)
* Fix paragraph source positions before tables with CRLF. (by @szdytom in https://github.com/kivikakk/comrak/pull/864)
* Zero-end columns adopt the widest end position in the path. (by @kivikakk in https://github.com/kivikakk/comrak/pull/868)

Stability:

* Update ranges for `is_cjk` to Unicode 18 & add fast path. (by @tats-u in https://github.com/kivikakk/comrak/pull/838)

Performance:

* Address `Node::collect_text` recursion and some wastefulness. (by @kivikakk in https://github.com/kivikakk/comrak/pull/847)
* Allocate one delimiter arena + byte scan table set per document. (by @kivikakk in https://github.com/kivikakk/comrak/pull/849)
* Autolink/sourcepos optimisations. (by @kivikakk in https://github.com/kivikakk/comrak/pull/850)
* Store exact-sized content in nodes during block phase. (by @kivikakk in https://github.com/kivikakk/comrak/pull/853)
* Special character detection in inline scanning considers context. (by @kivikakk in https://github.com/kivikakk/comrak/pull/856)
* Move 40 bytes of block-only data per node out of the arena. (by @kivikakk in https://github.com/kivikakk/comrak/pull/857)
* List sourcepos optimisations. (by @kivikakk in https://github.com/kivikakk/comrak/pull/866)

Dependency updates:

* Bump bon from 3.9.0 to 3.9.3. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/834)
* Bump emojis from 0.8.2 to 0.9.0. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/841)
* Bump smallvec from 1.15.1 to 1.15.2. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/835)
* Bump phf and phf_codegen from 0.13.1 to 0.14.0. (by @kivikakk in https://github.com/kivikakk/comrak/pull/842)
* Bump rustc-hash from 2.1.2 to 2.1.3. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/869)

Documentation:

* Clarified the LLM policy. (by @kivikakk in https://github.com/kivikakk/comrak/pull/865)

Build changes:

* Double test timeouts in CI. (by @kivikakk in https://github.com/kivikakk/comrak/pull/867)

Behind the scenes:

* Make `parser::autolink::check_domain` make sense. (by @kivikakk in https://github.com/kivikakk/comrak/pull/846)
* CodSpeed benches run against the GFM option-set too. (by @kivikakk in https://github.com/kivikakk/comrak/pull/854)


## New Contributors

* @szdytom made their first contribution in https://github.com/kivikakk/comrak/pull/836

Diff: https://github.com/kivikakk/comrak/compare/v0.55.0...v0.56.0


# [v0.55.0] - 2026-09-06

Security:

* Fixed two DoS issues, published as [GHSA-xg9p-p4jc-c46g](https://github.com/kivikakk/comrak/security/advisories/GHSA-xg9p-p4jc-c46g).
  * Both are in the `autolinks` extension, which are part of the `gfm` option set and fairly widely used, and so you almost certainly want to upgrade if you process untrusted content.

Stability:

* The `tagfilter` extension has been marked deprecated, and will be removed in Comrak 0.56.0. (by @kivikakk in https://github.com/kivikakk/comrak/pull/830)
  * It's not fit for any purpose; signed, the author.

Dependency updates:

* Bump emojis from 0.8.0 to 0.8.2 (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/825, https://github.com/kivikakk/comrak/pull/827)
* Bump clap from 4.5.60 to 4.6.1 (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/826)

Diff: https://github.com/kivikakk/comrak/compare/v0.54.0...v0.55.0


# [v0.54.0] - 2026-07-12

Changed APIs:

* Header/anchor renders been changed to improve accessibility (by @aozerova in https://github.com/kivikakk/comrak/pull/808)
  * The anchor no longer has `aria-hidden`, and gets a proper `aria-label`. It also now appears at the _end_ of the header, not the front.
* `html::collect_text` has been moved onto `Node` (by @kivikakk in https://github.com/kivikakk/comrak/pull/818)
* All items marked as deprecated has been removed. You've been warned! (by @kivikakk in https://github.com/kivikakk/comrak/pull/823)

New APIs:

* LaTeX-style math delimiters are now supported with an option! (by @blib in https://github.com/kivikakk/comrak/pull/809)
* Attribute support has been added! (by @kivikakk in https://github.com/kivikakk/comrak/pull/814, https://github.com/kivikakk/comrak/pull/816)
  * They aren't exposed in any formatter yet, so you'll need a custom formatter.
  * Attribute parsing can be enabled on headers, fenced code blocks, inline code spans, and links and images.
  * Aaaand the parsing code was cleaned up a bit :) (by @KevSlashNull in https://github.com/kivikakk/comrak/pull/817)
* Semantic HTML for alerts/admonitions can now be used! (by @flying-sheep in https://github.com/kivikakk/comrak/pull/822)

Bug fixes:

* Fix a CommonMark roundtripping failure when whitespace entities are place at emphasis boundaries (by @kivikakk in https://github.com/kivikakk/comrak/pull/750)
* Fix a crash in the CommonMark renderer with ordered lists nested in blockquotes (by @kivikakk in https://github.com/kivikakk/comrak/pull/815)

Dependency updates:

* Bump toml from `1.1.0+spec-1.1.0` to `1.1.2+spec-1.1.0` (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/819)


## New Contributors

* @blib made their first contribution in https://github.com/kivikakk/comrak/pull/809
* @KevSlashNull made their first contribution in https://github.com/kivikakk/comrak/pull/817
* @flying-sheep made their first contribution in https://github.com/kivikakk/comrak/pull/822

Diff: https://github.com/kivikakk/comrak/compare/v0.53.0...v0.54.0


# [v0.53.0] - 2026-07-02

Changed APIs:

* `--inplace` now accepts multiple arguments (by @ilkecan in https://github.com/kivikakk/comrak/pull/792)

Bug fixes:

* `~`, `~~~` and `:::` are escaped in CommonMark output (by @sandmor in https://github.com/kivikakk/comrak/pull/791)

Stability:

* AST now validated when formatting HTML and XML in debug builds (@aozerova in https://github.com/kivikakk/comrak/pull/800)

Dependency updates:

* Bump mshick/add-pr-comment from 2 to 2.8.2 (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/793)
* Bump peter-evans/create-pull-request from 8 to 8.1.0 (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/797)
* Bump CodSpeedHQ/action from 4 to 4.10.4 (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/794, https://github.com/kivikakk/comrak/pull/798, https://github.com/kivikakk/comrak/pull/799)
* Bump toml from 1.0.6+spec-1.1.0 to 1.1.0+spec-1.1.0 (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/810)
* Bump rustc-hash from 2.1.1 to 2.1.2 (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/811)
* GitHub Actions SHAs pinned with 90 day minimum age to avoid supply-chain nonsense (by @kivikakk in https://github.com/kivikakk/comrak/pull/802)

Documentation:

* Scoop installation instructions added to README (by @tats-u in https://github.com/kivikakk/comrak/pull/796)

Build changes:

* Alternative syntect backends are exposed as features (by @gjtorikian in https://github.com/kivikakk/comrak/pull/812)
  * **WASM users**: you will need to build with `--no-default-features`. Please read the pull request for more details; suggestions/fixes most appreciated!


## New Contributors

* @sandmor made their first contribution in https://github.com/kivikakk/comrak/pull/791
* @ilkecan made their first contribution in https://github.com/kivikakk/comrak/pull/792
* @aozerova made their first contribution in https://github.com/kivikakk/comrak/pull/800!

Diff: https://github.com/kivikakk/comrak/compare/v0.52.0...v0.53.0


# [v0.52.0] - 2026-04-04

Happy April!

Reverts:

* I had to remove the Typst formatter I was so happy about in the last release! This is very unfortunate. It turned out to be LLM-generated, and I just haven't had the time or energy to replace it myself. (by @kivikakk in https://github.com/kivikakk/comrak/pull/781)

Changed APIs:

* Deprecate the option name `header_ids` in favor of `header_id_prefix`, to make it clear that the option value actually adds a prefix to the `id` attribute, and add the `header_id_prefix_in_href` option, which adds the same prefix to generated `href`s. (by @miketheman in https://github.com/kivikakk/comrak/pull/776)
* Decouple greentext handling from blockquote parsing. (by @Martin005 in https://github.com/kivikakk/comrak/pull/789)
  * This means a lone `>` amongst blockquotes won't trigger greentext when enabled.

New APIs:

* Add parse option for char-based columns in `Sourcepos`. They report by default in byte columns according to the input UTF-8 source. (by @Martin005 in https://github.com/kivikakk/comrak/pull/779)
* Add block directive extension. (by @P-SiZK in https://github.com/kivikakk/comrak/pull/782)

Dependency updates:

* Bump toml from 1.0.3+spec-1.1.0 to 1.0.6+spec-1.1.0. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/778)
* I've lengthened the dependency cooldown in Dependabot to 90 days, given _gestures aimlessly_ the state of everything. (15c22fa2)

Documentation:

* Added a `CONTRIBUTING.md` that directs the reader to the README's contributing section. (ddae1558)

Build changes:

* Set `codegen-units = 1` for release builds. (suggested by @zamazan4ik, added in ea026ef3)

Behind the scenes:

* Stop fuzz targets regressing by adding the build to CI. (by @kivikakk in https://github.com/kivikakk/comrak/pull/771)


## New Contributors

* @P-SiZK made their first contribution in https://github.com/kivikakk/comrak/pull/782

Diff: https://github.com/kivikakk/comrak/compare/v0.51.0...v0.52.0


# [v0.51.0] - 2026-03-10

新年快乐! :) What a lovely assortment of improvements, fixes, and new contributors we have in this release. Of particular note, Comrak has gained initial support for [formatting to Typst](https://github.com/kivikakk/comrak/pull/763), thanks to @neilberkman!  This is a first cut and there are some known issues — see the PR — but I'm super happy to have folks testing it sooner rather than later!

Changed APIs:

* Add "css" to CLI's syntax highlighting options; set CSS as the default highlighting mode. (by @gjtorikian in https://github.com/kivikakk/comrak/pull/739)
* Allow raw nodes to be children of anything. (by @JeanMertz in https://github.com/kivikakk/comrak/pull/743)
* Support comma-delimited language tokens in Syntect plugin. (by @neilberkman in https://github.com/kivikakk/comrak/pull/752)

New APIs:

* Added `RenderPlugins::codefence_renderers` to register language-specific codefence renderers. (by @neilberkman in https://github.com/kivikakk/comrak/pull/751)
* Added `CodefenceRendererAdapter` for language-specific codefence rendering. Its `write` method receives parsed codefence language and metadata (`lang`, `meta`) alongside code and source position. (by @neilberkman in https://github.com/kivikakk/comrak/pull/751)
* Add `++insert++` extension and guillemet smart punctuation. (by @neilberkman in https://github.com/kivikakk/comrak/pull/754)
* Add Typst formatter. (by @neilberkman in https://github.com/kivikakk/comrak/pull/763)
* Add `compact_html` render option to suppress newlines in pretty-printing. (by @xvchris in https://github.com/kivikakk/comrak/pull/769)

Bug fixes:

* Don't wrap text in table cells in CommonMark output. (by @cinerea0 in https://github.com/kivikakk/comrak/pull/737)
* Fix incorrect `sourcepos` for inserted table cells. (by @Martin005 in https://github.com/kivikakk/comrak/pull/747)
* Fix HEEx nested element edge cases. (by @leandrocp in https://github.com/kivikakk/comrak/pull/749)
* Fix off-by-one in hex entity digit limit. (by @neilberkman in https://github.com/kivikakk/comrak/pull/753)

Dependency updates:

* Replace `unicode_categories` with `finl_unicode` for Unicode character categories. (by @Martin005 in https://github.com/kivikakk/comrak/pull/757)
* Bump bon from `3.8.2` to `3.9.0`. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/759)
* Bump clap from `4.5.54` to `4.5.60`. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/748, https://github.com/kivikakk/comrak/pull/756, https://github.com/kivikakk/comrak/pull/758, https://github.com/kivikakk/comrak/pull/766)
* Bump strum from `0.27.2` to `0.28.0`. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/765)
* Bump time from `0.3.36` to `0.3.47` in `/fuzz`. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/744)
* Bump toml from `0.9.10+spec-1.1.0` to `1.0.3+spec-1.1.0`. (by `@dependabot[bot]` in https://github.com/kivikakk/comrak/pull/742, https://github.com/kivikakk/comrak/pull/760, https://github.com/kivikakk/comrak/pull/767)

Documentation:

* Add `alerts` (admonitions) to README. (by @kritzelkrak in https://github.com/kivikakk/comrak/pull/761)
* Explain column counting in `LineColumn`, and fix shortcode context link. (by @Martin005 in https://github.com/kivikakk/comrak/pull/764)


## New Contributors

* @cinerea0 made their first contribution in https://github.com/kivikakk/comrak/pull/737
* @JeanMertz made their first contribution in https://github.com/kivikakk/comrak/pull/743
* @neilberkman made their first contribution in https://github.com/kivikakk/comrak/pull/751
* @kritzelkrak made their first contribution in https://github.com/kivikakk/comrak/pull/761
* @xvchris made their first contribution in https://github.com/kivikakk/comrak/pull/769

Diff: https://github.com/kivikakk/comrak/compare/v0.50.0...v0.51.0

