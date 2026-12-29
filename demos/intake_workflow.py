"""Turn request messages into tracked records and standard letters. Illustrative demo with synthetic data.

  * Reads labelled fields, and sends incomplete or unclear messages to a person
  * Keeps the first message of each conversation, so checking the same days again adds nothing
  * Allows only defined status changes, and records each one
  * Writes a letter only from an approved template with every field present
"""
from __future__ import annotations

import re
import sqlite3
from string import Template

FIELDS = {"name": r"Name", "town": r"Town", "year_built": r"Year built", "value": r"Estimated value"}
NEXT = {"New": {"In review", "Closed"}, "Needs details": {"In review", "Closed"},
        "In review": {"Responded", "Closed"}, "Responded": {"Closed"}, "Closed": set()}
LETTERS = {"received": Template("Dear $name,\n\nWe received your request about the property in $town. "
                                "Your reference is $reference.\n"),
           "details": Template("Dear $name,\n\nTo continue with request $reference, please send us: $missing.\n")}


def parse(body: str) -> tuple[dict, list[str]]:
    """Return (record, missing fields). A value that cannot be read counts as missing, never as a guess."""
    record = {}
    for field, label in FIELDS.items():
        found = re.findall(rf"^{label}[ \t]*:[ \t]*(\S.*?)[ \t]*$", body, re.I | re.M)
        record[field] = found[0] if len(set(found)) == 1 else None  # two different answers are unclear
    for field in ("year_built", "value"):
        digits = (record[field] or "").replace(",", "")
        record[field] = int(digits) if re.fullmatch(r"\d{1,12}", digits) else None
    if record["year_built"] and not 1700 <= record["year_built"] <= 2100:
        record["year_built"] = None
    return record, [f for f in FIELDS if record[f] is None]


class Intake:
    def __init__(self, database: str = ":memory:") -> None:
        self.db = sqlite3.connect(database)
        self.db.row_factory = sqlite3.Row
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS requests (id INTEGER PRIMARY KEY, conversation TEXT UNIQUE, "
                            "name TEXT, town TEXT, year_built INTEGER, value INTEGER, missing TEXT, status TEXT)")
            self.db.execute("CREATE TABLE IF NOT EXISTS changes (request INTEGER, old TEXT, new TEXT, person TEXT)")

    def close(self) -> None:
        self.db.close()

    def load(self, messages: list[dict]) -> int:
        """Add new conversations and return how many were added. Safe to run again on the same messages."""
        added = 0
        with self.db:
            for message in sorted(messages, key=lambda m: m["received"]):
                record, missing = parse(message["body"])
                added += self.db.execute(
                    "INSERT INTO requests (conversation, name, town, year_built, value, missing, status) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT (conversation) DO NOTHING",
                    (message["conversation"], *record.values(), ", ".join(missing),
                     "Needs details" if missing else "New")).rowcount
        return added

    def get(self, request: int) -> dict:
        row = self.db.execute("SELECT * FROM requests WHERE id = ?", (request,)).fetchone()
        if row is None:
            raise KeyError(f"No request {request}")
        return dict(row)

    def move(self, request: int, new: str, person: str) -> None:
        old = self.get(request)["status"]
        if new not in NEXT[old]:
            raise ValueError(f"A request cannot go from {old} to {new}")
        with self.db:
            self.db.execute("UPDATE requests SET status = ? WHERE id = ?", (new, request))
            self.db.execute("INSERT INTO changes VALUES (?, ?, ?, ?)", (request, old, new, person))

    def history(self, request: int) -> list[tuple[str, str, str]]:
        return [tuple(r) for r in self.db.execute("SELECT old, new, person FROM changes WHERE request = ?", (request,))]

    def letter(self, request: int, kind: str) -> str:
        row = self.get(request)
        values = {k: str(v).replace("_", " ") for k, v in row.items() if v not in (None, "")}
        try:
            return LETTERS[kind].substitute(values, reference=f"R-{request:04d}")
        except KeyError as absent:
            raise ValueError(f"No letter written: {absent.args[0]} is not available") from None


MESSAGES = [
    {"conversation": "c1", "received": 1,
     "body": "Name: Sample Person\nTown: Sampleton\nYear built: 1984\nEstimated value: 650,000"},
    {"conversation": "c1", "received": 3, "body": "Any news on my request?"},
    {"conversation": "c2", "received": 2, "body": "Name: Example Owner\nTown: Demoville\nYear built: not sure"},
]

if __name__ == "__main__":
    intake = Intake()
    print("Added", intake.load(MESSAGES), "then", intake.load(MESSAGES), "on the second run")
    intake.move(1, "In review", "Analyst")
    print("Request 1:", intake.get(1)["status"], intake.history(1))
    print("Request 2:", intake.get(2)["status"], "- missing", intake.get(2)["missing"])
    print("\n" + intake.letter(1, "received") + "\n" + intake.letter(2, "details"))
