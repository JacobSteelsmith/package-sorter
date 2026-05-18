# Design Document: Package Sorter

## Overview

The package sorter is a pure classification function that routes factory packages to one of three dispatch stacks (STANDARD, SPECIAL, or REJECTED) based on their physical dimensions and mass. It serves as the decision logic for a robotic arm in a factory automation system.

There is no front end, no web server, and no API layer. This is a Python module exposing a single pure function.

The function implements a simple decision matrix:
- **STANDARD**: Package is neither bulky nor heavy
- **SPECIAL**: Package is either bulky or heavy (but not both)
- **REJECTED**: Package is both bulky and heavy

A package is **bulky** if its volume ≥ 1,000,000 cm³ OR any single dimension ≥ 150 cm.
A package is **heavy** if its mass ≥ 20 kg.

## Architecture

The system is a single pure function with no external dependencies, side effects, or state. The architecture follows a simple pipeline:

```mermaid
flowchart TD
    A[Input: width, height, length, mass] --> B[Input Validation]
    B -->|Invalid| C[Raise ValueError]
    B -->|Valid| D[Classify Bulky]
    D --> E[Classify Heavy]
    E --> F{Bulky AND Heavy?}
    F -->|Yes| G[REJECTED]
    F -->|No| H{Bulky OR Heavy?}
    H -->|Yes| I[SPECIAL]
    H -->|No| J[STANDARD]
```

**Design Decisions:**
1. **Validation-first**: All inputs are validated before any classification logic runs. This ensures predictable error behavior and prevents partial classification on bad data.
2. **Pure function**: No side effects, no state, no I/O. This makes the function trivially testable and safe for concurrent use by multiple robotic arms.
3. **Single responsibility**: The function only classifies — it does not move packages, log results, or communicate with hardware.
4. **No front end**: This is purely a Python module. No web server, no API, no UI.

## Components and Interfaces

### Function Interface

```python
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
```

### Internal Helper Functions

```python
def _validate_inputs(width, height, length, mass) -> None:
    """
    Validate all inputs are positive finite numbers.
    Raises descriptive error on first invalid parameter found.
    """

def _is_bulky(width: float, height: float, length: float) -> bool:
    """Determine if a package is bulky based on volume and dimension thresholds."""

def _is_heavy(mass: float) -> bool:
    """Determine if a package is heavy based on mass threshold."""
```

### Module Structure

```
package_sorter/
├── __init__.py          # Exports sort function
├── sort.py              # sort(), _validate_inputs(), _is_bulky(), _is_heavy()
tests/
├── __init__.py
├── test_sort_properties.py   # Hypothesis property-based tests
├── test_sort_boundaries.py   # pytest boundary/example unit tests
```

## Data Models

### Input Parameters

| Parameter | Type          | Unit        | Constraint          |
|-----------|---------------|-------------|---------------------|
| width     | int or float  | centimeters | > 0, finite         |
| height    | int or float  | centimeters | > 0, finite         |
| length    | int or float  | centimeters | > 0, finite         |
| mass      | int or float  | kilograms   | > 0, finite         |

### Classification Thresholds

| Threshold        | Value         | Condition                    |
|------------------|---------------|------------------------------|
| Bulky (volume)   | 1,000,000 cm³ | volume ≥ threshold           |
| Bulky (dimension)| 150 cm        | any single dimension ≥ threshold |
| Heavy (mass)     | 20 kg         | mass ≥ threshold             |

### Output

| Output     | Condition                          |
|------------|------------------------------------|
| "STANDARD" | NOT bulky AND NOT heavy            |
| "SPECIAL"  | bulky XOR heavy                    |
| "REJECTED" | bulky AND heavy                    |

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Output is always a valid dispatch stack

*For any* valid input (positive finite numbers for width, height, length, and mass), the sort function SHALL return exactly one of the strings "STANDARD", "SPECIAL", or "REJECTED".

**Validates: Requirements 6.4**

### Property 2: Non-bulky, non-heavy packages go to STANDARD

*For any* package where volume (width × height × length) is less than 1,000,000 cm³ AND all dimensions (width, height, length) are less than 150 cm AND mass is less than 20 kg, the sort function SHALL return "STANDARD".

**Validates: Requirements 1.3, 2.2, 3.1**

### Property 3: Exactly-one-of bulky or heavy goes to SPECIAL

*For any* package where exactly one of the following is true: (a) the package is bulky (volume ≥ 1,000,000 cm³ OR any dimension ≥ 150 cm), or (b) the package is heavy (mass ≥ 20 kg) — but not both — the sort function SHALL return "SPECIAL".

**Validates: Requirements 1.1, 1.2, 2.1, 4.1, 4.2**

### Property 4: Both bulky and heavy goes to REJECTED

*For any* package that is both bulky (volume ≥ 1,000,000 cm³ OR any dimension ≥ 150 cm) AND heavy (mass ≥ 20 kg), the sort function SHALL return "REJECTED".

**Validates: Requirements 5.1, 5.2, 5.3**

### Property 5: Invalid inputs always raise exceptions

*For any* input where at least one parameter is not a positive finite number (i.e., is non-numeric, NaN, infinity, zero, or negative), the sort function SHALL raise an exception rather than returning a dispatch stack string.

**Validates: Requirements 7.1, 7.2, 7.3, 7.5**

## Error Handling

### Validation Errors

The function validates inputs in parameter order (width, height, length, mass) and raises an error on the first invalid parameter encountered:

| Invalid Condition | Exception Type | Error Message Pattern |
|---|---|---|
| Non-numeric type (str, bool, None, list, etc.) | TypeError | "{name} must be a number (int or float)" |
| NaN | ValueError | "{name} must be a finite number" |
| Infinity / -Infinity | ValueError | "{name} must be a finite number" |
| Zero or negative | ValueError | "{name} must be greater than zero" |

### Error Design Decisions

1. **Fail fast**: Validation occurs before classification. No partial results are produced.
2. **First-error reporting**: When multiple parameters are invalid, the error reports the first one encountered (in parameter order). This keeps error handling simple and deterministic.
3. **Descriptive messages**: Each error identifies which parameter is invalid and why, aiding debugging in the factory automation context.
4. **TypeError vs ValueError**: Non-numeric types raise `TypeError` (wrong type). Non-positive/non-finite numbers raise `ValueError` (wrong value). This follows Python conventions.
5. **bool rejection**: Python `bool` is a subclass of `int`, but booleans are explicitly rejected as invalid input since they represent logical values, not measurements.

## Testing Strategy

### Property-Based Testing

This feature is an ideal candidate for property-based testing because:
- It is a **pure function** with no side effects or state
- It has **clear universal properties** that must hold across all valid inputs
- The **input space is large** (four continuous numeric parameters)
- **Boundary behavior** is critical and Hypothesis strategies can target threshold values

**Library**: [Hypothesis](https://hypothesis.readthedocs.io/) (Python property-based testing)
**Test Runner**: [pytest](https://docs.pytest.org/)

**Configuration**:
- Minimum 100 examples per property test (via `@settings(max_examples=100)`)
- Custom strategies should bias toward boundary values (150 cm dimensions, 1,000,000 cm³ volume, 20 kg mass)
- Each test tagged with a comment: `# Feature: package-sorter, Property {number}: {property_text}`

### Test Plan

| Test Type | Coverage | Count |
|-----------|----------|-------|
| Property tests | All 5 correctness properties | 5 tests × 100+ examples |
| Unit tests (boundary) | Exact threshold values from Requirement 8 | ~6 examples |
| Unit tests (validation) | Validation-first ordering (Req 7.4), type errors (Req 7.3) | 3-4 examples |

### Unit Tests (Example-Based)

Boundary examples from Requirement 8 serve as concrete regression tests:
- Volume exactly 1,000,000 with mass < 20 → "SPECIAL"
- Dimension exactly 150 with mass < 20 → "SPECIAL"
- Mass exactly 20 with non-bulky dims → "SPECIAL"
- Volume 999,999 with mass < 20 → "STANDARD"
- Mass 19 with non-bulky dims → "STANDARD"
- Volume 1,000,000 with mass 20 → "REJECTED"

Validation ordering tests:
- Input with invalid width AND invalid mass → error mentions width (first parameter)
- Boolean input → raises TypeError
- None input → raises TypeError
