import json
from pathlib import Path
import unittest

from sync_registry_readme import refresh, stable_latest


class RegistrySyncTest(unittest.TestCase):
    def setUp(self):
        self.readme = (Path(__file__).resolve().parents[2] / "README.md").read_text()

    def test_all_five_and_idempotence(self):
        versions = dict.fromkeys(("dart_local_ai", "flutter_local_ai", "rust_local_ai",
                                  "python_local_ai", "typescript_local_ai"), "91.2.3")
        visited = []
        def lookup(name):
            visited.append(name)
            return versions[name]
        output = refresh(self.readme, lookup)
        self.assertCountEqual(visited, versions.keys())
        self.assertEqual(output.count("| 91.2.3 |"), 5)
        self.assertEqual(output, refresh(output, versions.__getitem__))
        marker = "<!-- registry-status:end -->"
        self.assertEqual(output.split(marker)[1], self.readme.split(marker)[1])

    def test_no_downgrade_and_unpublished(self):
        self.assertEqual(self.readme, refresh(self.readme, lambda _: None))
        def lookup(name):
            return "0.0.1" if name in {"flutter_local_ai", "rust_local_ai", "python_local_ai"} else None
        self.assertEqual(self.readme, refresh(self.readme, lookup))

    def test_prereleases_yanks_and_npm_tag(self):
        data = {"versions": [{"version": "0.5.0"}, {"version": "0.6.0-beta.1"},
                             {"version": "0.5.1", "retracted": True}]}
        self.assertEqual("0.5.0", stable_latest("pub", json.dumps(data)))
        payload = [{"vers": "0.2.1", "yanked": False}, {"vers": "0.2.2", "yanked": True}]
        self.assertEqual("0.2.1", stable_latest("crates", "\n".join(map(json.dumps, payload))))
        self.assertEqual("0.1.1", stable_latest("pypi", '{"releases":{"0.1.1":[{}],"0.1.2":[{"yanked":true}]}}'))
        self.assertIsNone(stable_latest("npm", '{"dist-tags":{"latest":"0.2.0-rc.1"}}'))

    def test_registry_failure_is_not_an_unpublished_package(self):
        def offline(_):
            raise TimeoutError("registry unavailable")
        with self.assertRaises(TimeoutError):
            refresh(self.readme, offline)


if __name__ == "__main__":
    unittest.main()
