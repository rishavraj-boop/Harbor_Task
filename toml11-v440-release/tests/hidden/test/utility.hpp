#ifndef TOML11_TEST_UTILITY_HPP
#define TOML11_TEST_UTILITY_HPP

#include <toml.hpp>
#include <toml11/format.hpp>
#include <toml11/value.hpp>

#include "doctest.h"

#include <array>
#include <deque>
#include <list>
#include <map>
#include <set>
#include <tuple>
#include <unordered_map>
#include <ostream>
#include <string>
#include <utility>
#include <vector>

#include <iostream>

template<typename TC>
toml::basic_value<TC> const& as_const(toml::basic_value<TC>& v) noexcept
{
    return v;
}

template<typename ... Ts>
std::vector<std::string> comments(Ts ... args)
{
    return std::vector<std::string>{std::move(args)...};
}

namespace toml
{
std::ostream& operator<<(std::ostream& os, const integer_format_info&);
std::ostream& operator<<(std::ostream& os, const floating_format_info&);
std::ostream& operator<<(std::ostream& os, const string_format_info&);
std::ostream& operator<<(std::ostream& os, const offset_datetime_format_info&);
std::ostream& operator<<(std::ostream& os, const local_datetime_format_info&);
std::ostream& operator<<(std::ostream& os, const local_date_format_info&);
std::ostream& operator<<(std::ostream& os, const local_time_format_info&);
std::ostream& operator<<(std::ostream& os, const array_format_info&);
std::ostream& operator<<(std::ostream& os, const table_format_info&);

} // toml
#endif// TOML11_TEST_UTILITY_HPP
