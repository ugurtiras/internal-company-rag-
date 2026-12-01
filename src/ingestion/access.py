"""Access labels a document may carry, and the labels a user may retrieve."""

from dataclasses import dataclass

PUBLIC_LABEL = "tum_calisanlar"
SECRET_LABEL = "ik_gizli"

# Every department is also a valid access label.
DEPARTMENT_LABELS = frozenset(
    {"muhendislik", "destek", "satis", "finans", "hukuk", "yonetim", "ik"}
)

ALLOWED_ACCESS_LABELS = frozenset({PUBLIC_LABEL, SECRET_LABEL}) | DEPARTMENT_LABELS


class InvalidScopeError(ValueError):
    """Raised when a user scope cannot be mapped to access labels."""


def is_valid_access_label(label: object) -> bool:
    """Return True only if label is one of the 9 known access labels."""
    return isinstance(label, str) and label in ALLOWED_ACCESS_LABELS


@dataclass(frozen=True)
class AccessScope:
    """Who is asking.

    A user always sees public documents plus their own department's documents.
    Anything else (``ik_gizli``, another department) must be granted explicitly
    through ``extra_labels``; nothing is inherited implicitly.
    """

    user_id: str
    department: str
    extra_labels: frozenset[str] = frozenset()


def allowed_labels(scope: AccessScope) -> frozenset[str]:
    """Resolve a user scope to the set of labels retrieval may return."""
    if not scope.user_id.strip():
        raise InvalidScopeError("user_id is required")
    if scope.department not in DEPARTMENT_LABELS:
        raise InvalidScopeError(f"unknown department: {scope.department!r}")
    unknown = {label for label in scope.extra_labels if not is_valid_access_label(label)}
    if unknown:
        raise InvalidScopeError(f"unknown extra labels: {sorted(unknown)}")
    return frozenset({PUBLIC_LABEL, scope.department}) | scope.extra_labels
