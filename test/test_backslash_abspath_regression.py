"""
Regression tests for backslash-rooted Windows absolute paths bypassing
universal-platform filepath validation on Python < 3.13.

Related issue: https://github.com/thombashi/pathvalidate/issues/<87>
"""

import pytest

from pathvalidate import ValidationError, is_valid_filepath, validate_filepath
from pathvalidate.error import ErrorReason


BACKSLASH_ROOTED_ABS_PATHS = [
    r"\Windows\System32\config\sam",
    r"\foo",
    r"\foo\bar",
    r"\..\..\..\Windows\System32",
    r"\etc\passwd",
]


@pytest.mark.parametrize("value", BACKSLASH_ROOTED_ABS_PATHS)
def test_validate_filepath_rejects_backslash_rooted_on_universal(value):
    """Backslash-rooted Windows absolute paths must be rejected on
    platform='universal', matching Python 3.13+ behaviour."""
    with pytest.raises(ValidationError) as exc:
        validate_filepath(value, platform="universal")
    assert exc.value.reason == ErrorReason.MALFORMED_ABS_PATH


@pytest.mark.parametrize("value", BACKSLASH_ROOTED_ABS_PATHS)
def test_is_valid_filepath_rejects_backslash_rooted_on_universal(value):
    assert is_valid_filepath(value, platform="universal") is False


def test_posix_absolute_still_rejected_on_universal():
    """Sanity check: the POSIX-style absolute path rejection fixed in
    v3.2.1 (issue #55) must still work."""
    assert is_valid_filepath("/etc/passwd", platform="universal") is False
    with pytest.raises(ValidationError) as exc:
        validate_filepath("/etc/passwd", platform="universal")
    assert exc.value.reason == ErrorReason.MALFORMED_ABS_PATH


def test_drive_prefixed_absolute_still_rejected_on_universal():
    """Sanity check: drive-prefixed Windows absolute paths must still be rejected."""
    assert is_valid_filepath(r"C:\Windows\System32", platform="universal") is False
    with pytest.raises(ValidationError) as exc:
        validate_filepath(r"C:\Windows\System32", platform="universal")
    assert exc.value.reason == ErrorReason.MALFORMED_ABS_PATH


def test_unc_absolute_still_rejected_on_universal():
    """Sanity check: UNC paths must still be rejected."""
    assert is_valid_filepath(r"\\server\share\file", platform="universal") is False


def test_backslash_rooted_accepted_on_windows_platform():
    """On platform='windows', a backslash-rooted path is a valid Windows
    absolute path (rooted at the current drive). This must NOT change."""
    validate_filepath(r"\foo", platform="windows")
    assert is_valid_filepath(r"\foo", platform="windows") is True


def test_relative_path_still_accepted_on_universal():
    """Sanity check: a normal relative path must still be accepted."""
    validate_filepath("foo/bar/baz", platform="universal")
    assert is_valid_filepath("foo/bar/baz", platform="universal") is True
