"""Cached risk lookup service. Illustrative demo: the model, scores and addresses are invented.

  * Normalizes an address and checks the cache before calling the slow external model
  * Requests for the same address at the same time share one model call
  * Retries a temporary failure, and never stores a failed result
  * Keeps location results apart from request history, so new values reuse an earlier lookup

Run `python -m demos.risk_lookup` for a short demo, or add `--serve` for a local web API.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import sys
import threading
import time
from collections.abc import Callable

SHORT = {"STREET": "ST", "AVENUE": "AVE", "ROAD": "RD", "DRIVE": "DR", "LANE": "LN", "NORTH": "N", "SOUTH": "S"}


class ModelUnavailable(Exception):
    """A temporary failure in the external model."""


def normalize(address: str) -> str:
    words = re.sub(r"[^A-Z0-9 ]", " ", str(address).upper()).split()
    if len(words) < 3 or not words[0][0].isdigit():
        raise ValueError("Enter a street number, street and town")
    return " ".join(SHORT.get(w, w) for w in words)


def invented_model(address: str) -> dict:
    """Stand-in for the external service: a repeatable score from 1 to 10 and a yearly loss rate."""
    score = hashlib.sha256(address.encode()).digest()[0] % 10 + 1
    return {"score": score, "loss_rate": round(0.0002 * score, 6)}


class RiskLookup:
    def __init__(self, model: Callable[[str], dict] = invented_model, database: str = ":memory:",
                 attempts: int = 3, wait: Callable[[float], None] = time.sleep) -> None:
        self.model, self.attempts, self.wait = model, attempts, wait
        self.db = sqlite3.connect(database, check_same_thread=False)
        self.db_lock = threading.Lock()
        self.address_locks = [threading.Lock() for _ in range(64)]  # a fixed number, shared by hash
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS locations (address TEXT PRIMARY KEY, result TEXT)")
            self.db.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, address TEXT, "
                            "value REAL, expected_loss REAL, cached INTEGER)")

    def close(self) -> None:
        self.db.close()

    def _stored(self, address: str) -> dict | None:
        with self.db_lock:
            row = self.db.execute("SELECT result FROM locations WHERE address = ?", (address,)).fetchone()
        return json.loads(row[0]) if row else None

    def _call_model(self, address: str) -> dict:
        for attempt in range(1, self.attempts + 1):
            try:
                return self.model(address)
            except ModelUnavailable:
                if attempt == self.attempts:
                    raise
                self.wait(0.1 * 2 ** attempt)

    def lookup(self, address: str, value: float) -> dict:
        address = normalize(address)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < 1e12:
            raise ValueError("Value must be a positive number")
        with self.address_locks[hash(address) % len(self.address_locks)]:  # a second request for this address waits here, then finds the stored result
            result = self._stored(address)
            cached = result is not None
            if not cached:
                result = self._call_model(address)
                with self.db_lock, self.db:
                    self.db.execute("INSERT INTO locations VALUES (?, ?)", (address, json.dumps(result)))
        loss = round(result["loss_rate"] * value, 2)
        with self.db_lock, self.db:
            self.db.execute("INSERT INTO history (address, value, expected_loss, cached) VALUES (?, ?, ?, ?)",
                            (address, value, loss, cached))
        return {"address": address, "score": result["score"], "expected_loss": loss, "cached": cached}

    def history(self) -> list[dict]:
        with self.db_lock:
            rows = self.db.execute("SELECT address, value, expected_loss, cached FROM history ORDER BY id").fetchall()
        return [dict(zip(("address", "value", "expected_loss", "cached"), (*r[:3], bool(r[3])))) for r in rows]


def web_api(service: RiskLookup) -> Callable:
    """A small WSGI application: POST /lookup and GET /history."""
    def app(environ: dict, start_response: Callable) -> list[bytes]:
        route = environ["REQUEST_METHOD"], environ.get("PATH_INFO", "")
        try:
            if route == ("POST", "/lookup"):
                size = int(environ.get("CONTENT_LENGTH") or 0)
                if size > 10_000:
                    raise ValueError("Request is too large")
                body = json.loads(environ["wsgi.input"].read(size))
                if not isinstance(body, dict):
                    raise ValueError("Send an object with address and value")
                status, reply = "200 OK", service.lookup(body.get("address", ""), body.get("value"))
            elif route == ("GET", "/history"):
                status, reply = "200 OK", service.history()
            else:
                status, reply = "404 Not Found", {"error": "Use POST /lookup or GET /history"}
        except ValueError as error:
            status, reply = "400 Bad Request", {"error": str(error)}
        except ModelUnavailable:
            status, reply = "503 Service Unavailable", {"error": "The model is unavailable. Try again later."}
        start_response(status, [("Content-Type", "application/json")])
        return [json.dumps(reply).encode()]
    return app


if __name__ == "__main__":
    lookup_service = RiskLookup()
    if "--serve" in sys.argv:
        from wsgiref.simple_server import make_server
        print("Local API on port 8000. Press Ctrl+C to stop.")
        make_server("localhost", 8000, web_api(lookup_service)).serve_forever()
    for demo_address, demo_value in (("12 North Example Street, Sampleton", 500_000),
                                     ("12 n. example st sampleton", 750_000), ("8 Demo Lane, Sampleton", 500_000)):
        print(lookup_service.lookup(demo_address, demo_value))
