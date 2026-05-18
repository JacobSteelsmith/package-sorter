# Requirements Document

## Introduction

This document defines the requirements for a package sorting function used by a robotic arm in a factory automation system. The function classifies packages into dispatch stacks based on their physical dimensions and mass, enabling the robotic arm to route each package to the correct handling area.

## Glossary

- **Sorter**: The sorting function that classifies packages into dispatch stacks
- **Package**: A physical item defined by its width, height, length (in centimeters), and mass (in kilograms)
- **Volume**: The product of a package's width, height, and length, measured in cubic centimeters (cm³)
- **Bulky_Package**: A package whose volume is greater than or equal to 1,000,000 cm³, or any single dimension is greater than or equal to 150 cm
- **Heavy_Package**: A package whose mass is greater than or equal to 20 kg
- **Dispatch_Stack**: A named destination where packages are routed; one of STANDARD, SPECIAL, or REJECTED
- **STANDARD_Stack**: The dispatch stack for packages that are neither bulky nor heavy
- **SPECIAL_Stack**: The dispatch stack for packages that are either bulky or heavy, but not both
- **REJECTED_Stack**: The dispatch stack for packages that are both bulky and heavy

## Requirements

### Requirement 1: Package Volume Classification

**User Story:** As a factory operator, I want the system to determine whether a package is bulky based on its dimensions, so that oversized packages are handled appropriately.

#### Acceptance Criteria

1. WHEN a package's volume (width × height × length) is greater than or equal to 1,000,000 cm³, THE Sorter SHALL classify the package as a Bulky_Package.
2. WHEN any single dimension (width, height, or length) of a package is greater than or equal to 150 cm, THE Sorter SHALL classify the package as a Bulky_Package, regardless of the package's total volume.
3. WHEN a package's volume is less than 1,000,000 cm³ AND all individual dimensions (width, height, and length) are each less than 150 cm, THE Sorter SHALL classify the package as not bulky.
4. IF a package meets both the volume threshold (criterion 1) and the single-dimension threshold (criterion 2), THEN THE Sorter SHALL classify the package as a single Bulky_Package classification (not duplicated).

### Requirement 2: Package Mass Classification

**User Story:** As a factory operator, I want the system to determine whether a package is heavy based on its mass, so that overweight packages are handled appropriately.

#### Acceptance Criteria

1. WHEN a package's mass is greater than or equal to 20 kg, THE Sorter SHALL classify the package as a Heavy_Package.
2. WHEN a package's mass is less than 20 kg, THE Sorter SHALL classify the package as not a Heavy_Package.
3. THE Sorter SHALL evaluate mass values with a precision of up to two decimal places (e.g., 19.99 kg is not heavy, 20.00 kg is heavy).

### Requirement 3: Dispatch to STANDARD Stack

**User Story:** As a factory operator, I want packages that are neither bulky nor heavy to be routed to the STANDARD stack, so that they can be processed by normal automated handling.

#### Acceptance Criteria

1. WHEN a package is not a Bulky_Package AND not a Heavy_Package, THE Sorter SHALL return the string "STANDARD".

### Requirement 4: Dispatch to SPECIAL Stack

**User Story:** As a factory operator, I want packages that are either bulky or heavy (but not both) to be routed to the SPECIAL stack, so that they receive appropriate manual handling.

#### Acceptance Criteria

1. WHEN a package is a Bulky_Package AND not a Heavy_Package, THE Sorter SHALL return the string "SPECIAL".
2. WHEN a package is a Heavy_Package AND not a Bulky_Package, THE Sorter SHALL return the string "SPECIAL".

### Requirement 5: Dispatch to REJECTED Stack

**User Story:** As a factory operator, I want packages that are both bulky and heavy to be rejected, so that unsafe or unhandleable packages are not processed.

#### Acceptance Criteria

1. WHEN a package is both a Bulky_Package AND a Heavy_Package, THE Sorter SHALL return the string "REJECTED".
2. WHEN a package has a volume of exactly 1,000,000 cm³ AND a mass of exactly 20 kg, THE Sorter SHALL return the string "REJECTED".
3. WHEN a package has any single dimension of exactly 150 cm AND a mass of exactly 20 kg, THE Sorter SHALL return the string "REJECTED".

### Requirement 6: Function Interface

**User Story:** As a developer, I want a well-defined function signature, so that I can integrate the sorting logic into the robotic arm controller.

#### Acceptance Criteria

1. THE Sorter SHALL expose a function with the signature `sort(width, height, length, mass)`.
2. THE Sorter SHALL accept width, height, and length as numeric values in centimeters.
3. THE Sorter SHALL accept mass as a numeric value in kilograms.
4. THE Sorter SHALL return exactly one of the strings: "STANDARD", "SPECIAL", or "REJECTED".

### Requirement 7: Input Validation

**User Story:** As a developer, I want the function to handle invalid inputs gracefully, so that the robotic arm does not malfunction due to bad data.

#### Acceptance Criteria

1. IF a dimension value (width, height, or length) is less than or equal to zero, THEN THE Sorter SHALL raise an exception indicating which dimension is invalid.
2. IF the mass value is less than or equal to zero, THEN THE Sorter SHALL raise an exception indicating that the mass is invalid.
3. IF any input parameter is not a finite numeric value (e.g., is a string, boolean, null, undefined, NaN, or Infinity), THEN THE Sorter SHALL raise an exception indicating that the parameter type is invalid.
4. WHEN the Sorter receives input parameters, THE Sorter SHALL validate all inputs before performing any classification logic.
5. IF multiple input parameters are invalid, THEN THE Sorter SHALL raise an exception indicating at least the first invalid parameter encountered.

### Requirement 8: Boundary Correctness

**User Story:** As a quality engineer, I want the sorting logic to handle boundary values correctly, so that packages at exact thresholds are classified deterministically.

#### Acceptance Criteria

1. WHEN a package's volume is exactly 1,000,000 cm³ AND all dimensions are less than 150 cm AND mass is less than 20 kg, THE Sorter SHALL classify the package as a Bulky_Package and return "SPECIAL".
2. WHEN exactly one dimension is 150 cm AND the other two dimensions are less than 150 cm AND the volume is less than 1,000,000 cm³ AND mass is less than 20 kg, THE Sorter SHALL classify the package as a Bulky_Package and return "SPECIAL".
3. WHEN a package's mass is exactly 20 kg AND volume is less than 1,000,000 cm³ AND all dimensions are less than 150 cm, THE Sorter SHALL classify the package as a Heavy_Package and return "SPECIAL".
4. WHEN a package's volume is exactly 999,999 cm³ AND all dimensions are less than 150 cm AND mass is less than 20 kg, THE Sorter SHALL classify the package as not bulky and return "STANDARD".
5. WHEN a package's mass is exactly 19 kg AND volume is less than 1,000,000 cm³ AND all dimensions are less than 150 cm, THE Sorter SHALL classify the package as not heavy and return "STANDARD".
6. WHEN a package's volume is exactly 1,000,000 cm³ AND mass is exactly 20 kg, THE Sorter SHALL classify the package as both a Bulky_Package and a Heavy_Package and return "REJECTED".
