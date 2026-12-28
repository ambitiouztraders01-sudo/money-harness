# money-harness

Minimal expense tracker CLI. Python standard library only, requires Python 3.9+.

## Usage

Run from any directory (expenses are stored in `./expenses.json` there):

```bash
PYTHONPATH=/workspace/projects/money-harness python3 -m money_harness add 12.50 lunch
PYTHONPATH=/workspace/projects/money-harness python3 -m money_harness add 3 coffee
PYTHONPATH=/workspace/projects/money-harness python3 -m money_harness list
PYTHONPATH=/workspace/projects/money-harness python3 -m money_harness total
```

Output:

```text
Added 12.50
2026-12-27     12.50  lunch
2026-12-27      3.00  coffee
15.50
```

## Data

`expenses.json` is a JSON array; each entry has `amount`, `note`, and `date`:

```json
[
  {"amount": 12.5, "note": "lunch", "date": "2026-12-27"}
]
```
