"""CLI: python -m money_harness {add|list|total} ..."""

import argparse
import json
import math
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

DATA_FILE = Path("expenses.json")


def load() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        expenses = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise SystemExit(f"error: cannot read {DATA_FILE}: {e}")
    if not isinstance(expenses, list) or not all(
        isinstance(e, dict)
        and isinstance(e.get("amount"), (int, float))
        and not isinstance(e.get("amount"), bool)
        and math.isfinite(e["amount"])
        and isinstance(e.get("note"), str)
        and isinstance(e.get("date"), str)
        for e in expenses
    ):
        raise SystemExit(f"error: {DATA_FILE} is not a valid expense list")
    return expenses


def save(expenses: list[dict]) -> None:
    tmp = DATA_FILE.with_name(DATA_FILE.name + ".tmp")
    tmp.write_text(json.dumps(expenses, indent=2), encoding="utf-8")
    tmp.replace(DATA_FILE)


def parse_amount(text: str) -> Decimal:
    try:
        amount = Decimal(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"invalid amount: {text!r}")
    if not amount.is_finite() or amount <= 0:
        raise argparse.ArgumentTypeError("amount must be a positive finite number")
    try:
        amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except InvalidOperation:
        raise argparse.ArgumentTypeError("amount is too large")
    if amount <= 0:
        raise argparse.ArgumentTypeError("amount must be at least 0.01")
    return amount


def main() -> None:
    parser = argparse.ArgumentParser(prog="money-harness")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add an expense")
    p_add.add_argument("amount", type=parse_amount)
    p_add.add_argument("note", nargs="*", default=[])

    sub.add_parser("list", help="list expenses")
    sub.add_parser("total", help="print total")

    args = parser.parse_args()
    expenses = load()

    if args.command == "add":
        expenses.append(
            {"amount": float(args.amount), "note": " ".join(args.note), "date": date.today().isoformat()}
        )
        save(expenses)
        print(f"Added {args.amount:.2f}")
    elif args.command == "list":
        if not expenses:
            print("No expenses.")
        for e in expenses:
            print(f"{e['date']}  {e['amount']:>8.2f}  {e['note']}")
    else:  # total
        total = sum((Decimal(str(e["amount"])) for e in expenses), Decimal("0"))
        print(f"{total:.2f}")


if __name__ == "__main__":
    main()
