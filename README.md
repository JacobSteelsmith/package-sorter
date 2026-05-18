# Package Sorter

A pure Python function that classifies factory packages into dispatch stacks based on their physical dimensions and mass. Designed as the decision logic for a robotic arm in a factory automation system.

## Classification Rules

| Output       | Condition                                      |
|--------------|------------------------------------------------|
| `"STANDARD"` | Package is neither bulky nor heavy             |
| `"SPECIAL"`  | Package is either bulky or heavy (but not both)|
| `"REJECTED"` | Package is both bulky and heavy                |

A package is **bulky** if:
- Its volume (width × height × length) ≥ 1,000,000 cm³, OR
- Any single dimension ≥ 150 cm

A package is **heavy** if:
- Its mass ≥ 20 kg

## Usage

```python
from package_sorter import sort

sort(10, 10, 10, 5)       # "STANDARD" — small and light
sort(200, 200, 200, 5)    # "SPECIAL"  — bulky but not heavy
sort(10, 10, 10, 25)      # "SPECIAL"  — heavy but not bulky
sort(200, 200, 200, 25)   # "REJECTED" — both bulky and heavy
```

### Parameters

| Parameter | Type         | Unit        | Constraint        |
|-----------|--------------|-------------|-------------------|
| `width`   | int or float | centimeters | > 0, finite       |
| `height`  | int or float | centimeters | > 0, finite       |
| `length`  | int or float | centimeters | > 0, finite       |
| `mass`    | int or float | kilograms   | > 0, finite       |

Invalid inputs (non-numeric, NaN, infinity, zero, or negative) raise `TypeError` or `ValueError`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Testing

The test suite uses **pytest** for unit tests and **Hypothesis** for property-based tests.

```bash
# Run all tests
.venv/bin/pytest tests/ -v

# Run only property-based tests
.venv/bin/pytest tests/test_sort_properties.py -v

# Run only boundary/unit tests
.venv/bin/pytest tests/test_sort_boundaries.py -v
```

### Test Coverage

| Test Type        | File                          | What it validates                          |
|------------------|-------------------------------|--------------------------------------------|
| Property tests   | `test_sort_properties.py`     | 5 correctness properties (100+ examples each) |
| Boundary tests   | `test_sort_boundaries.py`     | Exact threshold values and input validation |

### Correctness Properties

1. Output is always one of `"STANDARD"`, `"SPECIAL"`, or `"REJECTED"`
2. Non-bulky, non-heavy packages → `"STANDARD"`
3. Exactly one of bulky or heavy → `"SPECIAL"`
4. Both bulky and heavy → `"REJECTED"`
5. Invalid inputs always raise exceptions

## Project Structure

```
package_sorter/
├── __init__.py              # Exports sort()
├── sort.py                  # sort(), _validate_inputs(), _is_bulky(), _is_heavy()
tests/
├── __init__.py
├── test_sort_properties.py  # Hypothesis property-based tests
├── test_sort_boundaries.py  # pytest boundary/unit tests
requirements.txt
README.md
```
