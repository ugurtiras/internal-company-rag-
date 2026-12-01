import pytest

from src.ingestion.access import (
    ALLOWED_ACCESS_LABELS,
    AccessScope,
    InvalidScopeError,
    allowed_labels,
    is_valid_access_label,
)


def test_known_labels_are_valid() -> None:
    assert is_valid_access_label("tum_calisanlar")
    assert is_valid_access_label("ik_gizli")


def test_unknown_label_is_invalid() -> None:
    assert not is_valid_access_label("herkes")


def test_empty_or_missing_label_is_invalid() -> None:
    assert not is_valid_access_label(None)
    assert not is_valid_access_label("")


def test_nine_labels_exist() -> None:
    assert len(ALLOWED_ACCESS_LABELS) == 9


def test_scope_sees_public_plus_own_department_only() -> None:
    labels = allowed_labels(AccessScope(user_id="u1", department="ik"))

    assert labels == {"tum_calisanlar", "ik"}
    assert "ik_gizli" not in labels
    assert "finans" not in labels


def test_extra_labels_must_be_granted_explicitly() -> None:
    scope = AccessScope(user_id="u1", department="ik", extra_labels=frozenset({"ik_gizli"}))

    assert "ik_gizli" in allowed_labels(scope)


def test_unknown_department_is_rejected() -> None:
    with pytest.raises(InvalidScopeError, match="unknown department"):
        allowed_labels(AccessScope(user_id="u1", department="pazarlama"))


def test_unknown_extra_label_is_rejected() -> None:
    scope = AccessScope(user_id="u1", department="ik", extra_labels=frozenset({"herkes"}))

    with pytest.raises(InvalidScopeError, match="unknown extra labels"):
        allowed_labels(scope)


def test_empty_user_is_rejected() -> None:
    with pytest.raises(InvalidScopeError, match="user_id"):
        allowed_labels(AccessScope(user_id="  ", department="ik"))
