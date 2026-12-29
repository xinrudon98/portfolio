"""Failure-safe spreadsheet and database sync. Illustrative demo with synthetic data.

New rows get an ID. The database change is committed only after the new file has
been written, checked and swapped in. If any step fails, both sides are restored.
"""
from __future__ import annotations

import csv
import os
import shutil
import sqlite3
import tempfile
from pathlib import Path

FIELDS = ["id", "item", "status"]


def read_rows(path: str | Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != FIELDS:
            raise ValueError("Unexpected columns")
        return list(reader)


def write_rows(path: str | Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def sync(sheet: str | Path, database: str | Path, fail_at: str | None = None) -> tuple[int, int]:
    """Return (added, updated). fail_at simulates an error at 'write', 'check' or 'commit'."""
    sheet = Path(sheet)
    new, backup = sheet.with_suffix(".new"), sheet.with_suffix(".backup")
    db = sqlite3.connect(database, isolation_level=None)
    swapped = False
    try:
        db.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, item TEXT, status TEXT)")
        db.execute("BEGIN IMMEDIATE")
        rows, added, updated = read_rows(sheet), 0, 0
        for row in rows:
            if not row["id"]:
                values = (row["item"], row["status"])
                row["id"] = str(db.execute("INSERT INTO items (item, status) VALUES (?, ?)", values).lastrowid)
                added += 1
                continue
            stored = db.execute("SELECT item, status FROM items WHERE id = ?", (row["id"],)).fetchone()
            if stored is None:
                raise ValueError(f"ID {row['id']} is in the sheet but not in the database")
            if stored != (row["item"], row["status"]):
                db.execute("UPDATE items SET item = ?, status = ? WHERE id = ?",
                           (row["item"], row["status"], row["id"]))
                updated += 1

        if added:  # only new IDs change the sheet
            if fail_at == "write":
                raise OSError("Simulated write failure")
            write_rows(new, rows)
            if fail_at == "check":
                new.write_text("damaged", encoding="utf-8")
            if read_rows(new) != rows:
                raise ValueError("The new file does not match the expected rows")
            shutil.copy2(sheet, backup)
            os.replace(new, sheet)
            swapped = True
        if fail_at == "commit":
            raise sqlite3.OperationalError("Simulated commit failure")
        db.execute("COMMIT")
        return added, updated
    except Exception:
        if db.in_transaction:
            db.execute("ROLLBACK")
        if swapped:
            os.replace(backup, sheet)
        raise
    finally:
        new.unlink(missing_ok=True)
        backup.unlink(missing_ok=True)
        db.close()


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        sheet, database = Path(folder, "sheet.csv"), Path(folder, "demo.db")
        write_rows(sheet, [{"id": "", "item": "Sample A", "status": "New"},
                           {"id": "", "item": "Sample B", "status": "New"}])
        original = sheet.read_bytes()
        for step in ("write", "check", "commit"):
            try:
                sync(sheet, database, fail_at=step)
            except Exception as error:
                state = "unchanged" if sheet.read_bytes() == original else "CHANGED"
                print(f"Failure at {step}: {error}. Sheet is {state}.")
        print("Normal run, (added, updated):", sync(sheet, database))
        rows = read_rows(sheet)
        rows[0]["status"] = "Done"
        write_rows(sheet, rows)
        print("After one edit, (added, updated):", sync(sheet, database))
        print("Run again, (added, updated):", sync(sheet, database))


if __name__ == "__main__":
    main()
