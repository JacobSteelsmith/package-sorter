"""Boundary and example-based unit tests for the package sorter."""

import pytest

from package_sorter import sort


class TestValidationOrdering:
    """Tests for validation ordering and type errors (Requirements 7.3, 7.4, 7.5)."""

    def test_invalid_width_and_invalid_mass_reports_width_first(self):
        """When both width and mass are invalid, error mentions width (first parameter).

        Validates: Requirements 7.4, 7.5
        """
        with pytest.raises(TypeError, match="width"):
            sort("invalid", 10, 10, "also_invalid")

    def test_boolean_input_raises_type_error(self):
        """Boolean True passed as width raises TypeError (bool is not accepted).

        Validates: Requirements 7.3
        """
        with pytest.raises(TypeError):
            sort(True, 10, 10, 10)

    def test_none_input_raises_type_error(self):
        """None passed as height raises TypeError.

        Validates: Requirements 7.3
        """
        with pytest.raises(TypeError):
            sort(10, None, 10, 10)


class TestBoundaryValues:
    """Tests for exact boundary/threshold values (Requirements 8.1-8.6)."""

    def test_volume_exactly_1_000_000_with_mass_under_20_returns_special(self):
        """Volume exactly 1,000,000 cm³ (100×100×100), mass < 20 kg → SPECIAL.

        Validates: Requirements 8.1
        """
        result = sort(100, 100, 100, 10)
        assert result == "SPECIAL"

    def test_single_dimension_exactly_150_with_mass_under_20_returns_special(self):
        """One dimension exactly 150 cm (volume=150, well under 1M), mass < 20 kg → SPECIAL.

        Validates: Requirements 8.2
        """
        result = sort(150, 1, 1, 10)
        assert result == "SPECIAL"

    def test_mass_exactly_20_with_non_bulky_dimensions_returns_special(self):
        """Mass exactly 20 kg, non-bulky dimensions (10×10×10=1000 cm³) → SPECIAL.

        Validates: Requirements 8.3
        """
        result = sort(10, 10, 10, 20)
        assert result == "SPECIAL"

    def test_volume_exactly_999_999_with_mass_under_20_returns_standard(self):
        """Volume exactly 999,999 cm³ (99.9999×100×100), mass < 20 kg → STANDARD.

        Validates: Requirements 8.4
        """
        result = sort(99.9999, 100, 100, 10)
        assert result == "STANDARD"

    def test_mass_exactly_19_with_non_bulky_dimensions_returns_standard(self):
        """Mass exactly 19 kg, non-bulky dimensions (10×10×10=1000 cm³) → STANDARD.

        Validates: Requirements 8.5
        """
        result = sort(10, 10, 10, 19)
        assert result == "STANDARD"

    def test_volume_exactly_1_000_000_with_mass_exactly_20_returns_rejected(self):
        """Volume exactly 1,000,000 cm³ (100×100×100) AND mass exactly 20 kg → REJECTED.

        Validates: Requirements 8.6
        """
        result = sort(100, 100, 100, 20)
        assert result == "REJECTED"
