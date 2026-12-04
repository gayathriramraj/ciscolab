# CPU Monitoring — TDD and BDD mini lab

Duration: approximately 18 minutes, excluding installation. Python 3.10+ and VS Code recommended. No server, database or frontend required.

## Requirement
Alert when CPU utilization is 80% or above. Assume valid CPU values between 0 and 100.

| CPU | Alert |
|---|---|
| 79 | inactive |
| 80 | active |
| 85 | active |

## Setup
Extract the ZIP and open the `tdd-bdd-demo` folder in VS Code. Open a terminal in that folder.

```bash
python -m venv .venv
```

Activate the environment: Windows PowerShell: `.venv\Scripts\Activate.ps1`; Linux/macOS: `source .venv/bin/activate`. Alternatively select the environment using VS Code's Python: Select Interpreter command and open a new terminal.

```bash
python -m pip install -r requirements.txt
```

## Files
- `monitor.feature`: business-readable BDD scenarios.
- `test_cpu.py`: three unit tests used to demonstrate TDD.
- `cpu.py`: application business rule (supplied in its final refactored form).
- `test_monitor.py`: binds Gherkin steps to the real Python function.

## Guided lab sequence

### 1. Define behavior (BDD)
Read `monitor.feature`. Agree on the Given (input), When (action), Then (expected outcome) for each scenario. No application logic is needed for this discussion.

### 2. RED — tests first
Read `test_cpu.py`. Replace the contents of `cpu.py` with this placeholder:

```python
def is_high_cpu(cpu):
    return False
```

Run:
```bash
python -m pytest test_cpu.py -v
```
Expected: 2 failed, 1 passed. The placeholder fails the two alert cases for the intended reason.

### 3. GREEN — implement the rule
Replace only `cpu.py`:
```python
def is_high_cpu(cpu):
    if cpu >= 80:
        return True
    else:
        return False
```
Run the same test command. Expected: 3 passed. Do not change the tests to make them pass.

### 4. REFACTOR — improve the implementation
Replace `cpu.py` with:
```python
CPU_ALERT_THRESHOLD = 80


def is_high_cpu(cpu):
    return cpu >= CPU_ALERT_THRESHOLD
```
Run the same test command. Expected: 3 passed. The code is simpler and the behavior is unchanged.

### 5. Execute BDD
Read `test_monitor.py`. `scenarios()` loads the feature file. `@given` parses the CPU input and exposes it as `cpu_value`. `@when` calls the real business function and exposes `alert_status`. `@then` compares that status to the expected Gherkin value. `target_fixture` passes values between steps.

```bash
python -m pytest test_monitor.py -v
```
Expected: 3 passed.

Flow: `monitor.feature` -> pytest-bdd -> `test_monitor.py` -> `cpu.py` -> assertion.

### 6. Execute everything
```bash
python -m pytest -v
```
Expected: 6 passed.

### 7. Introduce a defect and observe regression
Change `>=` to `>` in `cpu.py`. Run all tests again. Expected: 2 failed, 4 passed. The unit test and BDD scenario for 80% both fail. Restore `>=` and rerun; expect 6 passed.

## Discussion
TDD drives implementation through Red–Green–Refactor. BDD uses shared examples to clarify business behavior and can automate those examples with Gherkin step definitions. In this small demo both test the same function; they are not browser or end-to-end tests. A real team may automate BDD scenarios before or alongside TDD as well.
