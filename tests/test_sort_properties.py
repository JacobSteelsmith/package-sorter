"""Property-based tests for the package sorter using Hypothesis."""

import math

import pytest
from hypothesis import given, settings, assume, note
from hypothesis import strategies as st

from package_sorter import sort


# Strategies for invalid inputs
invalid_types = st.one_of(
    st.text(),
    st.booleans(),
    st.none(),
    st.lists(st.integers(), max_size=3),
)

invalid_numeric = st.one_of(
    st.just(float("nan")),
    st.just(float("inf")),
    st.just(float("-inf")),
    st.just(0),
    st.just(0.0),
    st.floats(max_value=0, allow_nan=False, allow_infinity=False),
    st.integers(max_value=0),
)

# Valid positive finite numbers for use in non-invalid positions
valid_positive = st.floats(min_value=0.01, max_value=1000, allow_nan=False, allow_infinity=False)


# Feature: package-sorter, Property 5: Invalid inputs always raise exceptions
# **Validates: Requirements 7.1, 7.2, 7.3, 7.5**
@given(
    invalid_value=st.one_of(invalid_types, invalid_numeric),
    position=st.integers(min_value=0, max_value=3),
    fill_values=st.tuples(valid_positive, valid_positive, valid_positive, valid_positive),
)
@settings(max_examples=100)
def test_property_5_invalid_inputs_raise_exceptions(invalid_value, position, fill_values):
    """Property 5: For any input where at least one parameter is not a positive
    finite number, the sort function SHALL raise an exception rather than
    returning a dispatch stack string."""
    args = list(fill_values)
    args[position] = invalid_value

    with pytest.raises((TypeError, ValueError)):
        sort(*args)


# Feature: package-sorter, Property 2: Non-bulky, non-heavy packages go to STANDARD
# **Validates: Requirements 1.3, 2.2, 3.1**
@given(
    width=st.floats(min_value=0.01, max_value=149.99, allow_nan=False, allow_infinity=False),
    height=st.floats(min_value=0.01, max_value=149.99, allow_nan=False, allow_infinity=False),
    length=st.floats(min_value=0.01, max_value=149.99, allow_nan=False, allow_infinity=False),
    mass=st.floats(min_value=0.01, max_value=19.99, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100)
def test_property_2_non_bulky_non_heavy_packages_go_to_standard(width, height, length, mass):
    """Property 2: For any package where volume (width × height × length) is less
    than 1,000,000 cm³ AND all dimensions are less than 150 cm AND mass is less
    than 20 kg, the sort function SHALL return "STANDARD"."""
    volume = width * height * length
    assume(volume < 1_000_000)

    result = sort(width, height, length, mass)
    assert result == "STANDARD"


# Feature: package-sorter, Property 1: Output is always a valid dispatch stack
# **Validates: Requirements 6.4**
@given(
    width=st.floats(min_value=0.01, max_value=1e6, allow_nan=False, allow_infinity=False),
    height=st.floats(min_value=0.01, max_value=1e6, allow_nan=False, allow_infinity=False),
    length=st.floats(min_value=0.01, max_value=1e6, allow_nan=False, allow_infinity=False),
    mass=st.floats(min_value=0.01, max_value=1e6, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100)
def test_property_1_output_is_always_valid_dispatch_stack(width, height, length, mass):
    """Property 1: For any valid input (positive finite numbers for width, height,
    length, and mass), the sort function SHALL return exactly one of the strings
    "STANDARD", "SPECIAL", or "REJECTED"."""
    result = sort(width, height, length, mass)
    assert result in {"STANDARD", "SPECIAL", "REJECTED"}


# Feature: package-sorter, Property 3: Exactly-one-of bulky or heavy goes to SPECIAL
# **Validates: Requirements 1.1, 1.2, 2.1, 4.1, 4.2**


# Strategy for dimensions that make a package bulky via volume (>= 1,000,000 cm³)
# We pick three dimensions whose product >= 1,000,000 while each < 150
@st.composite
def bulky_by_volume_dims(draw):
    """Generate dimensions where volume >= 1,000,000 but no single dim >= 150."""
    # Pick width and height such that width * height is large enough
    # that length can push volume over 1,000,000 while staying < 150
    width = draw(st.floats(min_value=67, max_value=149.99, allow_nan=False, allow_infinity=False))
    height = draw(st.floats(min_value=67, max_value=149.99, allow_nan=False, allow_infinity=False))
    # length needs to be >= 1_000_000 / (width * height) to make volume >= 1,000,000
    min_length = 1_000_000 / (width * height)
    # Ensure min_length <= 149.99 so we can generate a valid dim < 150
    assume(min_length <= 149.99)
    length = draw(st.floats(min_value=min_length, max_value=149.99, allow_nan=False, allow_infinity=False))
    return width, height, length


# Strategy for dimensions that make a package bulky via a single dimension >= 150
@st.composite
def bulky_by_dimension(draw):
    """Generate dimensions where at least one dimension >= 150."""
    # Pick which dimension is the big one
    big_dim = draw(st.floats(min_value=150, max_value=10000, allow_nan=False, allow_infinity=False))
    other1 = draw(st.floats(min_value=0.01, max_value=200, allow_nan=False, allow_infinity=False))
    other2 = draw(st.floats(min_value=0.01, max_value=200, allow_nan=False, allow_infinity=False))
    position = draw(st.integers(min_value=0, max_value=2))
    dims = [other1, other2, other1]  # placeholder
    dims[position] = big_dim
    # Fill the other positions
    others = [other1, other2]
    idx = 0
    for i in range(3):
        if i != position:
            dims[i] = others[idx]
            idx += 1
    return dims[0], dims[1], dims[2]


# Combined strategy for bulky dimensions (either by volume or by dimension)
bulky_dims = st.one_of(bulky_by_volume_dims(), bulky_by_dimension())


# Strategy for non-bulky dimensions: volume < 1,000,000 AND all dims < 150
@st.composite
def non_bulky_dims(draw):
    """Generate dimensions where volume < 1,000,000 and all dims < 150."""
    width = draw(st.floats(min_value=0.01, max_value=99, allow_nan=False, allow_infinity=False))
    height = draw(st.floats(min_value=0.01, max_value=99, allow_nan=False, allow_infinity=False))
    # Ensure length keeps volume < 1,000,000 and stays < 150
    max_length = min(149.99, 999_999 / (width * height))
    assume(max_length > 0.01)
    length = draw(st.floats(min_value=0.01, max_value=max_length, allow_nan=False, allow_infinity=False))
    # Double-check constraints
    assume(width < 150 and height < 150 and length < 150)
    assume(width * height * length < 1_000_000)
    return width, height, length


@given(
    dims=bulky_dims,
    mass=st.floats(min_value=0.01, max_value=19.99, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100)
def test_property_3_special_bulky_not_heavy(dims, mass):
    """Property 3 (part a): Bulky but not heavy packages go to SPECIAL."""
    width, height, length = dims
    volume = width * height * length
    # Confirm preconditions: package is bulky and not heavy
    is_bulky = volume >= 1_000_000 or width >= 150 or height >= 150 or length >= 150
    assume(is_bulky)
    assume(mass < 20)

    result = sort(width, height, length, mass)
    assert result == "SPECIAL", (
        f"Expected SPECIAL for bulky (vol={volume}, dims={width},{height},{length}) "
        f"and not heavy (mass={mass}), got {result}"
    )


@given(
    dims=non_bulky_dims(),
    mass=st.floats(min_value=20, max_value=10000, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100)
def test_property_3_special_heavy_not_bulky(dims, mass):
    """Property 3 (part b): Heavy but not bulky packages go to SPECIAL."""
    width, height, length = dims
    volume = width * height * length
    # Confirm preconditions: package is heavy and not bulky
    assume(mass >= 20)
    assume(volume < 1_000_000)
    assume(width < 150 and height < 150 and length < 150)

    result = sort(width, height, length, mass)
    assert result == "SPECIAL", (
        f"Expected SPECIAL for heavy (mass={mass}) and not bulky "
        f"(vol={volume}, dims={width},{height},{length}), got {result}"
    )


# Feature: package-sorter, Property 4: Both bulky and heavy goes to REJECTED
# **Validates: Requirements 5.1, 5.2, 5.3**
@given(
    data=st.data(),
)
@settings(max_examples=100)
def test_property_4_both_bulky_and_heavy_goes_to_rejected(data):
    """Property 4: For any package that is both bulky (volume >= 1,000,000 cm³ OR
    any dimension >= 150 cm) AND heavy (mass >= 20 kg), the sort function SHALL
    return "REJECTED"."""
    # Strategy: generate packages that are both bulky AND heavy
    # Mass >= 20 kg (biased toward boundary)
    mass = data.draw(
        st.one_of(
            st.just(20.0),
            st.just(20.01),
            st.floats(min_value=20.0, max_value=1e6, allow_nan=False, allow_infinity=False),
        ),
        label="mass",
    )

    # Generate bulky dimensions using one of two strategies:
    # 1) Any single dimension >= 150 cm
    # 2) Volume >= 1,000,000 cm³
    bulky_strategy = data.draw(st.integers(min_value=0, max_value=2), label="bulky_strategy")

    if bulky_strategy == 0:
        # Strategy: one dimension >= 150 (biased toward boundary)
        big_dim = data.draw(
            st.one_of(
                st.just(150.0),
                st.just(150.01),
                st.floats(min_value=150.0, max_value=1e4, allow_nan=False, allow_infinity=False),
            ),
            label="big_dimension",
        )
        other1 = data.draw(
            st.floats(min_value=0.01, max_value=200.0, allow_nan=False, allow_infinity=False),
            label="other_dim_1",
        )
        other2 = data.draw(
            st.floats(min_value=0.01, max_value=200.0, allow_nan=False, allow_infinity=False),
            label="other_dim_2",
        )
        # Randomly assign which dimension is the big one
        position = data.draw(st.integers(min_value=0, max_value=2), label="big_dim_position")
        dims = [other1, other2, other2]
        dims[position] = big_dim
        width, height, length = dims[0], dims[1], dims[2]
    elif bulky_strategy == 1:
        # Strategy: volume >= 1,000,000 cm³ via cube root approach
        # cube_root(1_000_000) = 100, so dims around 100 each give volume at threshold
        dim_min = data.draw(
            st.one_of(
                st.just(100.0),
                st.floats(min_value=80.0, max_value=200.0, allow_nan=False, allow_infinity=False),
            ),
            label="dim_base",
        )
        width = data.draw(
            st.floats(min_value=dim_min, max_value=dim_min * 2, allow_nan=False, allow_infinity=False),
            label="width",
        )
        height = data.draw(
            st.floats(min_value=dim_min, max_value=dim_min * 2, allow_nan=False, allow_infinity=False),
            label="height",
        )
        # Ensure volume >= 1,000,000
        min_length = 1_000_000 / max(width * height, 0.01)
        length = data.draw(
            st.floats(
                min_value=min_length,
                max_value=max(min_length * 2, min_length + 100),
                allow_nan=False,
                allow_infinity=False,
            ),
            label="length",
        )
    else:
        # Strategy: both conditions met - dimension >= 150 AND volume >= 1,000,000
        width = data.draw(
            st.one_of(
                st.just(150.0),
                st.floats(min_value=150.0, max_value=1000.0, allow_nan=False, allow_infinity=False),
            ),
            label="width",
        )
        height = data.draw(
            st.floats(min_value=50.0, max_value=500.0, allow_nan=False, allow_infinity=False),
            label="height",
        )
        length = data.draw(
            st.floats(min_value=50.0, max_value=500.0, allow_nan=False, allow_infinity=False),
            label="length",
        )

    # Verify preconditions: package must be bulky AND heavy
    volume = width * height * length
    is_bulky = volume >= 1_000_000 or width >= 150 or height >= 150 or length >= 150
    is_heavy = mass >= 20

    assume(is_bulky and is_heavy)
    assume(width > 0 and height > 0 and length > 0 and mass > 0)

    result = sort(width, height, length, mass)
    assert result == "REJECTED"
