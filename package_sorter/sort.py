"""Package sorter module for classifying packages into dispatch stacks."""


def sort(width: float, height: float, length: float, mass: float) -> str:
    """
    Classify a package into a dispatch stack based on dimensions and mass.

    Args:
        width: Package width in centimeters (must be > 0, finite number)
        height: Package height in centimeters (must be > 0, finite number)
        length: Package length in centimeters (must be > 0, finite number)
        mass: Package mass in kilograms (must be > 0, finite number)

    Returns:
        One of "STANDARD", "SPECIAL", or "REJECTED"

    Raises:
        TypeError: If any input is not a numeric type (int or float)
        ValueError: If any input is non-positive, NaN, or infinite
    """
    _validate_inputs(width, height, length, mass)

    bulky = _is_bulky(width, height, length)
    heavy = _is_heavy(mass)

    if bulky and heavy:
        return "REJECTED"
    if bulky or heavy:
        return "SPECIAL"
    return "STANDARD"


def _validate_inputs(width, height, length, mass) -> None:
    """
    Validate all inputs are positive finite numbers.
    Raises descriptive error on first invalid parameter found.
    """
    import math

    params = [("width", width), ("height", height), ("length", length), ("mass", mass)]

    for name, value in params:
        # Check type first: must be int or float, but not bool
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be a number (int or float)")

        # Check for NaN and infinity
        if math.isnan(value) or math.isinf(value):
            raise ValueError(f"{name} must be a finite number")

        # Check for zero or negative
        if value <= 0:
            raise ValueError(f"{name} must be greater than zero")


def _is_bulky(width: float, height: float, length: float) -> bool:
    """Determine if a package is bulky based on volume and dimension thresholds."""
    volume = width * height * length
    if volume >= 1_000_000:
        return True
    if width >= 150 or height >= 150 or length >= 150:
        return True
    return False


def _is_heavy(mass: float) -> bool:
    """Determine if a package is heavy based on mass threshold."""
    return mass >= 20
