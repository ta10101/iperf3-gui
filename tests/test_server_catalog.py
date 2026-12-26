import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import server_catalog as sc
from server_data import SERVERS


def entry(host="a.example", port="5201-5209", **kw):
    e = {"IP/HOST": host, "PORT": port, "OPTIONS": "-R,-6,-u", "GB/S": "10",
         "CONTINENT": "Europe", "COUNTRY": "DK", "SITE": "Copenhagen", "PROVIDER": "X"}
    e.update(kw)
    return e


class ParseTests(unittest.TestCase):
    def test_snapshot_is_complete_and_titles_are_unique(self):
        catalog = sc.parse_servers(SERVERS)
        self.assertEqual(sc.count_servers(catalog), len(SERVERS))
        for presets in catalog.values():
            self.assertEqual(len({p.title for p in presets}), len(presets))
        self.assertEqual(sc.default_preset(catalog["Europe"]).host, sc.DEFAULT_HOST)

    def test_fields(self):
        (p,) = sc.parse_servers([entry(port="5200-5209")])["Europe"]
        self.assertEqual((p.title, p.port, p.port_low, p.port_high, p.udp, p.ipv6),
                         ("Denmark — Copenhagen (X)", "5201", 5200, 5209, True, True))
        (p,) = sc.parse_servers([entry(port="9200", OPTIONS="-R")])["Europe"]
        self.assertEqual((p.port, p.port_high, p.udp, p.ipv6), ("9200", 9200, False, False))

    def test_unsafe_or_malformed_entries_are_skipped(self):
        bad = [entry(host=h) for h in ("-s", "--logfile", "a b", "", "a\n-s", "x;y")]
        bad += [entry(port=p) for p in ("", "0", "70000", "5209-5201", "abc", "1,2")]
        self.assertEqual(sc.parse_servers(bad + [None, 3]), {})
        with self.assertRaises(ValueError):
            sc.parse_servers({"error": "x"})

    def test_duplicates(self):
        presets = sc.parse_servers([entry("a.example"), entry("b.example"), entry("A.example")])["Europe"]
        self.assertEqual([p.title for p in presets],
                         ["Denmark — Copenhagen (X) — a.example", "Denmark — Copenhagen (X) — b.example"])


class CacheTests(unittest.TestCase):
    def test_cache_used_when_valid_and_snapshot_otherwise(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "servers.json")
            with mock.patch.object(sc, "cache_path", return_value=path):
                self.assertIn("built in", sc.load_catalog()[1])
                with open(path, "w", encoding="utf-8") as f:
                    json.dump([entry(f"h{i}.example") for i in range(30)], f)
                with mock.patch.object(sc, "SNAPSHOT_DATE", "2000-01-01"):
                    catalog, source = sc.load_catalog()
                    self.assertEqual(sc.count_servers(catalog), 30)
                    self.assertIn("downloaded", source)
                    with open(path, "w") as f:
                        f.write("{broken")
                    self.assertIn("built in", sc.load_catalog()[1])


if __name__ == "__main__":
    unittest.main()
