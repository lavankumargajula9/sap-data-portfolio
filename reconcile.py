"""Reconcile two order-line extracts at their original document grain."""

import argparse
import csv
import re
import sqlite3
import sys
from contextlib import closing
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(path):
    seen = set()
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        required = ["order_id", "item", "currency", "net_amount"]
        if reader.fieldnames != required:
            raise ValueError(f"{path}: expected {required}")
        for number, row in enumerate(reader, 2):
            if None in row or not all(row.values()):
                raise ValueError(f"{path}:{number}: incomplete row")
            order, item, currency, amount = (row[key].strip() for key in required)
            if not (order.isdecimal() and item.isdecimal()) or (order, item) in seen:
                raise ValueError(f"{path}:{number}: invalid or duplicate order/item")
            seen.add((order, item))
            if currency not in {"USD", "EUR"} or not re.fullmatch(
                r"-?[0-9]{1,12}(?:\.[0-9]{1,2})?", amount
            ):
                raise ValueError(
                    f"{path}:{number}: expected USD or EUR with at most two decimals"
                )
            yield order, item, currency, int(Decimal(amount) * 100)


def reconcile(source, target):
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        for name, path in (("source", source), ("target", target)):
            db.execute(
                f"CREATE TABLE {name}(order_id TEXT,item TEXT,currency TEXT,cents INTEGER,PRIMARY KEY(order_id,item))"
            )
            db.executemany(f"INSERT INTO {name} VALUES(?,?,?,?)", rows(path))
        return db.execute((ROOT / "reconcile.sql").read_text()).fetchall()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "target"):
        parser.add_argument("--" + name, type=Path, default=ROOT / (name + ".csv"))
    parser.add_argument(
        "--strict", action="store_true", help="Exit 1 when any mismatch exists"
    )
    args = parser.parse_args()
    try:
        results = reconcile(args.source, args.target)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "order_id",
            "item",
            "source_currency",
            "target_currency",
            "source_cents",
            "target_cents",
            "status",
        ]
    )
    writer.writerows(results)
    if args.strict and any(r["status"] != "matched" for r in results):
        sys.exit(1)
