import io
import json
import threading
import unittest

from demos import risk_lookup as lookup


class RiskLookupTests(unittest.TestCase):
    def service(self, *args, **options):
        service = lookup.RiskLookup(*args, **options)
        self.addCleanup(service.close)
        return service

    def test_same_address_in_two_formats_calls_the_model_once(self):
        calls = []
        service = self.service(lambda a: calls.append(a) or {"score": 5, "loss_rate": 0.001})
        first = service.lookup("12 North Example Street, Sampleton", 1000)
        second = service.lookup("12 n. example st sampleton", 3000)
        self.assertEqual(len(calls), 1)
        self.assertEqual((first["cached"], second["cached"], second["expected_loss"]), (False, True, 3.0))
        self.assertEqual(len(service.history()), 2)

    def test_simultaneous_requests_share_one_model_call(self):
        calls, start = [], threading.Barrier(12)

        def slow(address):
            calls.append(address)
            threading.Event().wait(0.05)
            return {"score": 1, "loss_rate": 0.001}

        service = self.service(slow)

        def request():
            start.wait()
            service.lookup("1 Demo Road Sampleton", 100)

        threads = [threading.Thread(target=request) for _ in range(12)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual((len(calls), len(service.history())), (1, 12))

    def test_temporary_failure_is_retried_and_never_stored(self):
        failures = [2]

        def unreliable(address):
            if failures[0]:
                failures[0] -= 1
                raise lookup.ModelUnavailable
            return {"score": 2, "loss_rate": 0.001}

        service = self.service(unreliable, attempts=2, wait=lambda seconds: None)
        with self.assertRaises(lookup.ModelUnavailable):
            service.lookup("1 Demo Road Sampleton", 100)
        self.assertEqual(service.history(), [])
        self.assertFalse(service.lookup("1 Demo Road Sampleton", 100)["cached"])

    def test_web_api_status_codes(self):
        def unavailable(address):
            raise lookup.ModelUnavailable

        def call(method, path, body=b"", model=lookup.invented_model):
            seen = []
            reply = lookup.web_api(self.service(model, wait=lambda seconds: None))(
                {"REQUEST_METHOD": method, "PATH_INFO": path, "CONTENT_LENGTH": str(len(body)),
                 "wsgi.input": io.BytesIO(body)},
                lambda status, headers: seen.append(status[:3]))
            json.loads(b"".join(reply))
            return seen[0]

        good = json.dumps({"address": "1 Demo Road Sampleton", "value": 100}).encode()
        self.assertEqual(call("POST", "/lookup", good), "200")
        self.assertEqual(call("GET", "/history"), "200")
        self.assertEqual(call("GET", "/other"), "404")
        self.assertEqual(call("POST", "/lookup", good, unavailable), "503")
        for bad in (b"{", b"[]", b"{}", b'{"address": "1 Demo Road Sampleton", "value": -1}',
                    b'{"address": "1 Demo Road Sampleton", "value": NaN}'):
            self.assertEqual(call("POST", "/lookup", bad), "400", bad)
