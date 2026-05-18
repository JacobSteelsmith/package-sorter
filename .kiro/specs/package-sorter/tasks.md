# Implementation Plan: Package Sorter

## Overview

Implement a Python module exposing a single pure function `sort(width, height, length, mass)` that classifies factory packages into dispatch stacks (STANDARD, SPECIAL, or REJECTED) based on physical dimensions and mass. The implementation uses pytest for testing and Hypothesis for property-based testing.

## Tasks

- [x] 1. Set up project structure and module skeleton
  - [x] 1.1 Create package_sorter module with sort.py and __init__.py
    - Create `package_sorter/` directory with `__init__.py` that exports `sort`
    - Create `package_sorter/sort.py` with function stubs for `sort`, `_validate_inputs`, `_is_bulky`, `_is_heavy`
    - Create `tests/` directory with `__init__.py`, `test_sort_properties.py`, `test_sort_boundaries.py`
    - _Requirements: 6.1, 6.2, 6.3, 6.4_

- [x] 2. Implement input validation
  - [x] 2.1 Implement _validate_inputs function
    - Check each parameter in order (width, height, length, mass)
    - Raise `TypeError` for non-numeric types (including bool, str, None, list, etc.)
    - Raise `ValueError` for NaN, infinity, zero, or negative values
    - Stop at first invalid parameter and include parameter name in error message
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

  - [x] 2.2 Write property test for input validation
    - **Property 5: Invalid inputs always raise exceptions**
    - **Validates: Requirements 7.1, 7.2, 7.3, 7.5**

  - [x] 2.3 Write unit tests for validation ordering and type errors
    - Test that invalid width AND invalid mass → error mentions width (first parameter)
    - Test that boolean input → raises TypeError
    - Test that None input → raises TypeError
    - _Requirements: 7.3, 7.4, 7.5_

- [x] 3. Implement classification logic
  - [x] 3.1 Implement _is_bulky helper function
    - Return True if volume (width × height × length) ≥ 1,000,000 cm³
    - Return True if any single dimension ≥ 150 cm
    - Return False otherwise
    - _Requirements: 1.1, 1.2, 1.3, 1.4_

  - [x] 3.2 Implement _is_heavy helper function
    - Return True if mass ≥ 20 kg
    - Return False otherwise
    - _Requirements: 2.1, 2.2, 2.3_

  - [x] 3.3 Implement sort function with dispatch logic
    - Call `_validate_inputs` first
    - Determine bulky and heavy classifications
    - Return "REJECTED" if both bulky and heavy
    - Return "SPECIAL" if exactly one of bulky or heavy
    - Return "STANDARD" if neither bulky nor heavy
    - _Requirements: 3.1, 4.1, 4.2, 5.1, 6.1, 6.4_

  - [x] 3.4 Write property test for valid output values
    - **Property 1: Output is always a valid dispatch stack**
    - **Validates: Requirements 6.4**

  - [x] 3.5 Write property test for STANDARD classification
    - **Property 2: Non-bulky, non-heavy packages go to STANDARD**
    - **Validates: Requirements 1.3, 2.2, 3.1**

  - [x] 3.6 Write property test for SPECIAL classification
    - **Property 3: Exactly-one-of bulky or heavy goes to SPECIAL**
    - **Validates: Requirements 1.1, 1.2, 2.1, 4.1, 4.2**

  - [x] 3.7 Write property test for REJECTED classification
    - **Property 4: Both bulky and heavy goes to REJECTED**
    - **Validates: Requirements 5.1, 5.2, 5.3**

- [x] 4. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Boundary and integration tests
  - [x] 5.1 Write unit tests for boundary values
    - Volume exactly 1,000,000 cm³ with mass < 20 kg → "SPECIAL"
    - Single dimension exactly 150 cm with mass < 20 kg → "SPECIAL"
    - Mass exactly 20 kg with non-bulky dimensions → "SPECIAL"
    - Volume exactly 999,999 cm³ with mass < 20 kg → "STANDARD"
    - Mass exactly 19 kg with non-bulky dimensions → "STANDARD"
    - Volume exactly 1,000,000 cm³ with mass exactly 20 kg → "REJECTED"
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6_

- [x] 6. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties using Hypothesis
- Unit tests validate specific boundary examples and edge cases using pytest
- The module is a pure Python package with no external runtime dependencies

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["2.1", "3.1", "3.2"] },
    { "id": 2, "tasks": ["2.2", "2.3", "3.3"] },
    { "id": 3, "tasks": ["3.4", "3.5", "3.6", "3.7"] },
    { "id": 4, "tasks": ["5.1"] }
  ]
}
```
