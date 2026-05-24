"""Tests for tool_arg_rename."""

from __future__ import annotations

import pytest

from tool_arg_rename import (
    VALID_STYLES,
    rename,
    to_camel,
    to_kebab,
    to_pascal,
    to_snake,
)


# ---- single-string converters ---------------------------------------


@pytest.mark.parametrize(
    "input_, expected",
    [
        ("user_id", "user_id"),
        ("userId", "user_id"),
        ("UserId", "user_id"),
        ("user-id", "user_id"),
        ("USER_ID", "user_id"),
        ("user id", "user_id"),
        ("", ""),
    ],
)
def test_to_snake(input_, expected):
    assert to_snake(input_) == expected


@pytest.mark.parametrize(
    "input_, expected",
    [
        ("user_id", "userId"),
        ("userId", "userId"),
        ("user-id", "userId"),
        ("UserId", "userId"),
        ("full name", "fullName"),
        ("", ""),
    ],
)
def test_to_camel(input_, expected):
    assert to_camel(input_) == expected


@pytest.mark.parametrize(
    "input_, expected",
    [
        ("user_id", "UserId"),
        ("userId", "UserId"),
        ("user-id", "UserId"),
        ("", ""),
    ],
)
def test_to_pascal(input_, expected):
    assert to_pascal(input_) == expected


@pytest.mark.parametrize(
    "input_, expected",
    [
        ("user_id", "user-id"),
        ("userId", "user-id"),
        ("UserId", "user-id"),
        ("", ""),
    ],
)
def test_to_kebab(input_, expected):
    assert to_kebab(input_) == expected


# ---- rename: style ---------------------------------------------------


def test_rename_dict_to_snake_case():
    out = rename({"userId": 1, "fullName": "x"}, style="snake_case")
    assert out == {"user_id": 1, "full_name": "x"}


def test_rename_dict_to_camel_case():
    out = rename({"user_id": 1, "full_name": "x"}, style="camelCase")
    assert out == {"userId": 1, "fullName": "x"}


def test_rename_dict_to_pascal_case():
    out = rename({"user_id": 1}, style="PascalCase")
    assert out == {"UserId": 1}


def test_rename_dict_to_kebab_case():
    out = rename({"user_id": 1}, style="kebab-case")
    assert out == {"user-id": 1}


def test_rename_unknown_style_raises():
    with pytest.raises(ValueError):
        rename({"a": 1}, style="bogus")


def test_rename_no_style_no_mapping_is_passthrough():
    src = {"a": 1, "b": 2}
    out = rename(src)
    assert out == src


# ---- rename: mapping -------------------------------------------------


def test_rename_mapping_explicit():
    out = rename({"old_name": 1, "x": 2}, mapping={"old_name": "new_name"})
    assert out == {"new_name": 1, "x": 2}


def test_rename_mapping_overrides_style():
    # style would produce "user_id", but mapping overrides to "uid"
    out = rename({"userId": 1}, style="snake_case", mapping={"userId": "uid"})
    assert out == {"uid": 1}


def test_rename_mapping_with_unknown_key_no_op():
    out = rename({"a": 1}, mapping={"b": "c"})
    assert out == {"a": 1}


# ---- skip ---------------------------------------------------------


def test_rename_skip_keeps_original():
    out = rename(
        {"userId": 1, "rawId": 2},
        style="snake_case",
        skip=["rawId"],
    )
    assert out == {"user_id": 1, "rawId": 2}


# ---- recursive ----------------------------------------------------


def test_rename_recursive_into_nested_dict():
    out = rename(
        {"data": {"userId": 1, "fullName": "x"}},
        style="snake_case",
        recursive=True,
    )
    assert out == {"data": {"user_id": 1, "full_name": "x"}}


def test_rename_recursive_into_list_of_dicts():
    out = rename(
        {"items": [{"itemId": 1}, {"itemId": 2}]},
        style="snake_case",
        recursive=True,
    )
    assert out == {"items": [{"item_id": 1}, {"item_id": 2}]}


def test_rename_non_recursive_does_not_descend():
    out = rename(
        {"data": {"userId": 1}},
        style="snake_case",
    )
    # top-level "data" not renamed (already snake-ish), inner not touched
    assert out == {"data": {"userId": 1}}


def test_rename_list_of_scalars_unchanged():
    out = rename({"tags": ["A", "B"]}, style="snake_case", recursive=True)
    assert out == {"tags": ["A", "B"]}


def test_rename_recursive_skip_at_each_level():
    out = rename(
        {"raw": {"keepThis": 1}, "convertThis": 2},
        style="snake_case",
        skip=["raw", "keepThis"],
        recursive=True,
    )
    # "raw" key kept; "convertThis" → "convert_this"; nested "keepThis" kept
    assert out == {"raw": {"keepThis": 1}, "convert_this": 2}


# ---- input safety -------------------------------------------------


def test_rename_does_not_mutate_input():
    src = {"userId": 1}
    rename(src, style="snake_case")
    assert src == {"userId": 1}


def test_rename_non_string_keys_left_alone():
    out = rename({1: "x", "userId": "y"}, style="snake_case")
    assert out == {1: "x", "user_id": "y"}


def test_rename_non_dict_returned_unchanged():
    assert rename("string", style="snake_case") == "string"
    assert rename(42, style="snake_case") == 42
    assert rename(None, style="snake_case") is None


def test_rename_returns_new_dict():
    src = {"userId": 1}
    out = rename(src, style="snake_case")
    out["x"] = 999
    assert "x" not in src


def test_valid_styles_constant():
    assert "snake_case" in VALID_STYLES
    assert "camelCase" in VALID_STYLES
    assert "PascalCase" in VALID_STYLES
    assert "kebab-case" in VALID_STYLES
