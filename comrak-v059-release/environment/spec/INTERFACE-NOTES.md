# How our tests are built (comrak 0.59.0)

Our tests are the crate's unit tests of 0.59.0: `src/tests.rs` (helpers `html`, `html_opts`, `commonmark`, `xml`, `sourcepos`, ... built on the public API) and `src/tests/*.rs`, one module per feature. They are compiled **inside your crate**, so they use `crate::` paths: `crate::nodes::{Node, NodeValue, Sourcepos, ...}`, `crate::options`, `crate::parse_document`, `crate::format_html`, `crate::format_commonmark`, `crate::format_xml`, `crate::html::...`, `crate::plugins::...`, `crate::adapters::...`, `crate::try_parse_document`/`ParseCancelled`. Names and signatures must match `api-changes.diff` exactly (field names of `options::Extension`, `options::Parse`, `options::Render`, variants and fields of `NodeValue` and its structs).

- Default features are used (`cli`, `syntect-onig`, `bon`). Apply `Cargo.toml.diff` as it is: it adds the `attributes` feature (part of `cli`), `syntect-onig` / `syntect-fancy` and the new dependencies, all cached offline. Several of our tests are compiled only with these features.
- Every test function runs in its own process. A function that does not compile against your crate is cut and counts as failed; so do functions that panic or run past four minutes.
- Output of the formatters is compared byte for byte with the expected strings of the tests: HTML (`format_html`), CommonMark round trip (`format_commonmark`) and XML (`format_xml`), including `data-sourcepos` / `sourcepos` attributes. Where the release notes name an option, its default value is "off" unless the notes say otherwise.
- Tests are grouped for scoring in six features: sourcepos in characters; Obsidian callouts, comments and wikilinks; math and autolink; plugins, cancellation and Phoenix HEEx; attributes and block directives; CommonMark / HTML / XML output fixes (everything else).

## Exact behaviour of new features that the release notes do not spell out

### Obsidian callouts (`extension.ofm_callouts`)

- Header: the first line of a block quote, after the `>` and at most one space, must start with `[!`, then a non-empty
  payload up to the first `]`, then optionally exactly one fold mark (`+` = `CalloutFold::Expanded`, `-` = `Collapsed`, none =
  `None`), then either the end of the line or a whitespace character followed by the title. Anything else (`>  [!note]` with two
  spaces, `[!]`, a missing `]`, `]++`, text glued to `]`) is an ordinary block quote. The payload is split at the first `|`:
  before it is the type, after it the metadata (`[!note|]` gives `Some("")`, `[!|]` gives type `""` and `Some("")`; without `|` the
  metadata is `None`). The type is normalized: trimmed, lowercased, and inner runs of whitespace replaced by one `-`
  (`[!My Type]` → `my-type`, `[! ]` → `""`). With both `alerts` and `ofm_callouts` on, callouts win.
- The callout ends like a block quote (a blank line ends it; lazy continuation lines join its body). A non-empty title becomes a
  `CalloutTitle` first child that holds the title parsed as block content (normally a paragraph; it may also be e.g. a code block);
  the title cannot share emphasis with the body. A title that is empty after removing comments still gives a `CalloutTitle`.
- HTML (`type`, `metadata` HTML-escaped; `data-callout-metadata` only when metadata is `Some`):
  ```
  <div class="callout" data-callout="TYPE" data-callout-metadata="META" data-callout-fold="none|expanded|collapsed">
  <div class="callout-title">Default title</div>        <- when there is no CalloutTitle
  <div class="callout-content">
  ...body blocks...
  </div>
  </div>
  ```
  With a custom title, the title part is `<div class="callout-title">\n` + the title's content (a paragraph is written without
  `<p>`, like in a tight list: `<strong>Bold</strong> and <em>italic</em>\n`) + `</div>\n<div class="callout-content">\n`.
  The default title is `NodeCallout::default_title()` (as documented in `api-changes.diff`): `note` → `Note`.
  With `sourcepos`, the callout `div` and the title `div` carry `data-sourcepos`.
- XML: `<callout type="TYPE" metadata="META" fold="none|expanded|collapsed">` (no `metadata` attribute when it is `None`;
  values escaped as other XML attributes, e.g. a tab is `&#9;`), containing `<callout_title>` (with the title's blocks) and then
  the body blocks.
- CommonMark output: `> [!TYPE|META]` (`|META` only when metadata is `Some`; an empty type without metadata is written `[! ]`),
  then the fold mark, then ` ` and the title on the same line if there is one (title content stays on one line; characters that
  would not re-parse, such as a newline or `:` in a fence info string, are written as entities `&#10;`, `&#58;`), then the body with
  `> ` prefixes. `> [!tip|right]- **Read**\n> Body\n` round-trips unchanged.

### Obsidian comments (`extension.ofm_comments`)

- Inline comment: `%%...%%` inside a line is a `CommentInline` (the `%%` markers are not in `literal`) and produces no HTML
  output (`x %%aa%% tail` → `<p>x  tail</p>`); `%%%%` is an empty comment. Inline comments do not span lines.
- Block comment: a line whose content (after the usual up to 3 spaces of indentation, inside any container) starts with `%%`
  **and has no other `%` in the rest of that line** opens a `MultilineComment`; it may interrupt a paragraph. It ends at the next
  `%%` on a later line (blank lines, headings, lists inside are all part of the comment); the text after that closing `%%` is parsed
  as the start of a new line (`%%\naa%%# heading` gives a heading). Unclosed, it runs to the end of its container. `%%a%b` +
  newline + `cc%%` is therefore not a comment, while `%%aa` + newline + `bb%%` is. If the opening line itself contains the closing
  `%%`, it is an inline comment in a paragraph (`%%aa%%# heading` → `<p># heading</p>`). Block comments produce no HTML and do not
  make a tight list loose unless they contain a blank line.
- Comments are not recognized inside code spans or code blocks.
- CommonMark output writes comments back as `%%literal%%` (block: `%%` + literal + `%%`). With the extension on, a literal
  `%%` in text is written as `\%%` so that it does not re-parse as a comment (`\%\%text\%\%` → `\%%text\%%`).

### Math, autolinks, directives, footnotes

- With `math_latex` and `math_dollars` both on, CommonMark output writes math with dollar delimiters (`\(x\)` → `$x$`,
  `\[y\]` → `$$y$$`); with only `math_latex` on it keeps `\(`/`\[`. Empty (`\(\)`, `\[\]`) or mismatched (`\[x\)`) LaTeX
  delimiters are not math: the backslash escapes are processed as normal text (`\(\)` → `<p>()</p>`).
- Autolink fixes (the "trio" of cmark-gfm differences, #843/#844): the URL scheme is matched case-insensitively (`HTTP://`,
  `Http://`, `FTP://` are linked, keeping their spelling); domains without a dot and with a port/userinfo are linked
  (`http://localhost/x`, `http://localhost:3000/admin`, `http://user:pass@www.example.com/`, `http://x`); a domain that starts with
  `-` or `.`, or is just `.`, is not linked (`http://-foo.com`, `http://.foo`). A URL inside the text of an inline link is not
  autolinked (`see [a [b] http://x.example.com/](y) now` gives one link to `y`).
- The two autolink DoS fixes: parsing must stay fast and must not overflow the stack: 10,000 consecutive email addresses
  (`a@b.co ` repeated, parsed in a thread with a 512 KiB stack) and `http://a.b` followed by 100,000 `)` (under one second).
- Block directives: the text after `:::` is the class list of the `div` (`:::foo bar` → `<div class="foo bar">`).
- A footnote reference label cannot contain `[` or `]`, even escaped: `x [^a[b]<c>] y` stays text.
