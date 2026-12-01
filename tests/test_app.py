import pytest

from main import build_parser, main


def test_parser_requires_a_command() -> None:
    with pytest.raises(SystemExit):
        main([])


def test_ask_requires_a_department() -> None:
    with pytest.raises(SystemExit):
        build_parser().parse_args(["ask", "soru"])


def test_ask_parses_scope_flags() -> None:
    args = build_parser().parse_args(
        ["ask", "izin kaç gün", "--department", "ik", "--extra-label", "ik_gizli"]
    )

    assert args.department == "ik"
    assert args.extra_label == ["ik_gizli"]
    assert args.question == "izin kaç gün"


def test_unknown_department_is_rejected() -> None:
    with pytest.raises(SystemExit):
        build_parser().parse_args(["ask", "soru", "--department", "pazarlama"])
