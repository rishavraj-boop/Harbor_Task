# Changelog

`tomland` uses [PVP Versioning][1].
The changelog is available [on GitHub][2].

## 1.3.3.3 – Jun 7, 2024

* Support up to GHC-9.10.
* Remove `transformers` dependency.
* Allow test case to work with `OverloadedStrings`

## 1.3.3.2 – Oct 5, 2022

* [#395](https://github.com/kowainik/tomland/issues/395):
  Support GHC-9.2.4.
* Upgrade `text` to version `2`.
* Upgrade `hedgehog` and `hspec`.

## 🍁 1.3.3.1 — Nov 8, 2021

* Disable building executables by default
* Bump up dependencies:
    * Allow `bytestring-0.11.*`
    * Allow `hashable-1.4.0.0`
    * Allow `megaparsec-9.2.0`
    * Allow `time-1.13`
    * Allow `transformers-0.6.*`

## 🥞 1.3.3.0 — Mar 14, 2021

* [#370](https://github.com/kowainik/tomland/issues/370):
  Support GHC-9.0.1.
* [#368](https://github.com/kowainik/tomland/issues/368):
  Upgrade `hashable` lower bound to 1.3.1.0.
* Sort keys in pretty printing by default.

## 🐂 1.3.2.0 — Feb 12, 2021

* [#186](https://github.com/kowainik/tomland/issues/186):
  Implement TOML difference. Add `decodeExact` and `decodeFileExact`.
* [#325](https://github.com/kowainik/tomland/issues/325):
  Add ability to one or multiline printing to `PrintOptions` for arrays.
* [#329](https://github.com/kowainik/tomland/issues/329):
  Add `_Hardcoded` codec and `hardcoded` combinator.
* [#333](https://github.com/kowainik/tomland/issues/333):
  Fix bug with parsing leading zeroes in numeric values.
* [#334](https://github.com/kowainik/tomland/issues/334):
  Escape unicode characters correctly in `encode`.
* [#364](https://github.com/kowainik/tomland/issues/364):
  Update GHC from `8.10.2` to `8.10.4`.
* [#358](https://github.com/kowainik/tomland/issues/358):
  Upgrade `parser-combinators` upper bound to allow `1.3`.

## 1.3.1.0 — Sep 21, 2020

* [#331](https://github.com/kowainik/tomland/issues/331):
  Support hexidecimal, octal and binary values with underscores.
* [#335](https://github.com/kowainik/tomland/issues/335):
  Consider table array keys in `tableMap`s as well.
* [#338](https://github.com/kowainik/tomland/issues/338):
  Allow `megaparsec-9.0` and `hspec-megaparsec-2.2`.
* Update GHC from `8.8.3` to `8.8.4`, from `8.10.1` to `8.10.2`.

