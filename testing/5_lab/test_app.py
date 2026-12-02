import pytest

from app import Figure


@pytest.mark.parametrize(
    ("figure_type", "expected_angles"),
    [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)],
)
def test_get_angles(figure_type, expected_angles):
    assert Figure(figure_type, 1).get_angles == expected_angles


def test_invalid_length():
    with pytest.raises(AssertionError, match="Довжина має бути більшою за 0"):
        Figure("квадрат", 0)


def test_invalid_type():
    with pytest.raises(AssertionError, match="Невідомий тип фігури"):
        Figure("коло", 1)


def test_unknown_type_uses_fallback():
    figure = Figure("квадрат", 1)
    figure.type = "коло"

    assert figure.get_angles == 0


def test_get_angles_without_assert():
    figure = Figure("трикутник", 1)
    figure.get_angles


def test_get_angles_with_assert():
    figure = Figure("трикутник", 1)

    assert figure.get_angles == 3
