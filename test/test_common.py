"""
.. codeauthor:: Tsuyoshi Hombashi <tsuyoshi.hombashi@gmail.com>
"""

import itertools

import pytest
from tcolorpy import tcolor

from pathvalidate import (
    InvalidCharError,
    ascii_symbols,
    is_valid_filename,
    is_valid_filepath,
    replace_ansi_escape,
    replace_unprintable_char,
    sanitize_filename,
    sanitize_filepath,
    unprintable_ascii_chars,
    validate_filename,
    validate_filepath,
)

from ._common import alphanum_chars


class Test_replace_unprintable_char:
    TARGET_CHARS = unprintable_ascii_chars
    NOT_TARGET_CHARS = alphanum_chars + ascii_symbols
    REPLACE_TEXT_LIST = ["", "_"]

    @pytest.mark.parametrize(
        ["value", "replace_text", "expected"],
        [
            ["A" + c + "B", rep, "A" + rep + "B"]
            for c, rep in itertools.product(TARGET_CHARS, REPLACE_TEXT_LIST)
        ]
        + [
            ["A" + c + "B", rep, "A" + c + "B"]
            for c, rep in itertools.product(NOT_TARGET_CHARS, REPLACE_TEXT_LIST)
        ]
        + [
            ["", "", ""],
        ],
    )
    def test_normal(self, value, replace_text, expected):
        assert replace_unprintable_char(value, replace_text) == expected

    @pytest.mark.parametrize(
        ["value", "expected"],
        [
            [None, TypeError],
            [1, TypeError],
            [True, TypeError],
        ],
    )
    def test_abnormal(self, value, expected):
        with pytest.raises(expected):
            replace_unprintable_char(value)


class Test_replace_ansi_escape:
    def test_normal(self):
        value = "test"
        ansi_value = tcolor(value, color="ffffff", bg_color="111111", styles=["bold"])
        assert replace_ansi_escape(ansi_value) == value


class Test_path_encoding:
    @pytest.mark.parametrize(
        ["operation", "prefix"],
        [
            [validate_filename, ""],
            [validate_filepath, "directory/"],
            [sanitize_filename, ""],
            [sanitize_filepath, "directory/"],
        ],
    )
    @pytest.mark.parametrize(
        ["name", "encoding"],
        [pytest.param("a\udcff.txt", "utf-8", id="surrogate"), ["\u00e9.txt", "ascii"]],
    )
    def test_unencodable_characters(self, operation, prefix, name, encoding):
        with pytest.raises(InvalidCharError) as error:
            operation(prefix + name, fs_encoding=encoding, platform="linux")

        assert error.value.fs_encoding == encoding
        assert isinstance(error.value.__cause__, UnicodeEncodeError)

    @pytest.mark.parametrize(
        ["is_valid", "value"],
        [
            [is_valid_filename, "a\udcff.txt"],
            [is_valid_filepath, "directory/a\udcff.txt"],
        ],
    )
    def test_is_valid_unencodable_characters(self, is_valid, value):
        assert is_valid(value, fs_encoding="utf-8", platform="linux") is False
