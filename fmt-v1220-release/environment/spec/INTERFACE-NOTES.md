# {fmt} 12.0.0 -> 12.2.0: what our tests call

`RELEASE-NOTES.md` is the changelog of 12.1.0 and 12.2.0 (the repository's own `ChangeLog.md` ends at 12.0.0). The repository's docs in `doc/` describe 12.0.0.

## Build

- Our checks replace `test/` with our copy of the 12.2.0 unit tests (googletest is vendored in `test/gtest`) and compile `src/format.cc`, `src/os.cc` and each of `args-test.cc`, `assert-test.cc`, `base-test.cc`, `chrono-test.cc`,
  `color-test.cc`, `compile-test.cc`, `enforce-checks-test.cc`, `format-test.cc`, `gtest-extra-test.cc`, `no-builtin-types-test.cc`, `os-test.cc`, `ostream-test.cc`, `printf-test.cc`, `ranges-test.cc`,
  `scan-test.cc`, `std-test.cc`, `unicode-test.cc`, `xchar-test.cc` with `g++ -std=c++20 -O0 -I include`, link one executable per test source (with googletest, `test-main.cc`, `gtest-extra.cc`, `util.cc`) and run every test
  case in a process of its own. (CMake is not used; the C API test `c-test.c`, the C++20 module test and the CMake/installation tests are not part of the checks, so `fmt-c`, the module target and the build-system items of the
  changelog are not tested.)
- A top-level item of a test source (a `TEST` block, a helper function, a class) that does not compile against your headers is cut out and its tests count as failed; library sources (`src/format.cc`, `src/os.cc`) that do
  not compile score 0. Keep the public names, signatures and the namespaces (`fmt`, `fmt::detail`) as the changelog and the tests of the existing API describe.
- The library is compiled in header+source mode like the default CMake build (`FMT_HEADER_ONLY` is not defined for `format-test` etc.).

## Internal and small public details the tests check (not all of them are in the changelog)

- Internal 128-bit integer: the fallback class `fmt::detail::uint128_fallback` is named `fmt::detail::uint128` in 12.2 (the tests do `using fmt::detail::uint128;`). It has a default constructor (zero), a `uint128(uint64_t)`
  constructor, a `uint128(uint64_t hi, uint64_t lo)` constructor, explicit conversion to `uint64_t` (the low 64 bits), `==`, `!=`, `<<` / `>>` by a shift count (shifts of 64 and more move the halves, the result of
  `uint128(1) << 112` is `uint128(0x1000000000000, 0)`), `+`, `+=`, `-` and `*` with the usual wrap-around semantics. `fmt::detail::uint128_t` is `conditional_t<FMT_USE_INT128, native_uint128, uint128>` and
  `detail::uintptr_t` is `uint128_t`. `detail::write_ptr<Char>(out, value, specs)` accepts such a `uint128_t` value, so `write_ptr<char>(it, bit_cast<uint128>(reinterpret_cast<void*>(0xface)), nullptr)` writes `0xface`.
- `fmt::is_contiguous<T>` is a class template with a single type parameter that derives from `detail::is_contiguous<T>`, so that a user can specialise it with `template <> struct fmt::is_contiguous<my_container> : std::true_type {}`
  (the partial specialisation that detects `data()`/`size()` lives in `detail::is_contiguous`); it is true for `std::string`, `fmt::string_view`, `std::vector<char>` and false for `std::list<char>`.
- printf: a format string that ends in a lone `%` (`"%"`, `"hello%"`, `"%1$d%"`) throws `format_error` with the message `invalid format string`.
- `fmt::formatted_size(FMT_COMPILE(...), args...)` and `fmt::format(FMT_COMPILE("{:} {}"), 42, p)` with a `const void*` argument work at compile time / in builds that disable the built-in types (`FMT_BUILTIN_TYPES=0`).
- `std::tm` formatting: `%z` prints the UTC offset of the `tm` (`-0800`), `%Ez` and `%Oz` print `-08:00` when `tm_gmtoff` is available; when the `tm` carries no zone information, formatting `%z` throws `format_error`
  with the message `no timezone`. `%Z` prints the `tm_zone` name (`EET`) when it is set; when `tm_zone` is a null pointer (or the `tm` has no zone name at all), formatting `%Z` throws `format_error` with the
  message `no timezone` (it must not print an empty string).
- `std::error_code` formatting (`fmt/std.h`): `{}` prints `<category name>:<value>` (`generic:42`, `system:-42`) and honours width and alignment (`{:>12}`, `{:12}` pad the whole text); `fmt::system_category()` is the
  category named `system`. `{:?}` prints the same text in double quotes (`"generic:42"`), and like strings, an `error_code` inside a range, map or tuple is written in this quoted (debug) form, so a
  `std::map<std::error_code, int>` prints as `{"generic:42": 0}`.
- Ranges: `fmt::is_container_adaptor<T>` is true for `std::stack`, `std::queue` and `std::priority_queue` (it detects the `container_type` member plus the adaptor interface) and a type that merely looks like a set with a
  `container_type` (a flat set) is formatted as a set; `fmt::range_format_kind<T, char>::value` is `fmt::range_format::disabled` for any range type `T` that also has the optional interface, i.e. member functions `has_value()` and `value()` (this
  covers the C++26 `std::optional` range support). The test type `optional_like<int>` has only `begin()`/`end()`, `has_value()` and the `value()` overloads; it has no `operator*`, `operator bool` or `value_type`.
