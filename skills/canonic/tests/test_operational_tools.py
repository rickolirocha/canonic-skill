from pathlib import Path
import importlib.util
import json
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class OperationalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_non_icm_routes_and_missing_inputs(self):
        self.put("AGENTS.md", "# Root\n[Rules](rules.md#regras)\n")
        self.put("rules.md", "# Regras\n")
        self.put("job.md", "# Job\n## Inputs\n- Working: \x60out/result.md\x60\n")
        module = load("check_references")
        design = module.scan(self.root)
        self.assertEqual(design["status"], "pass")
        self.assertTrue(any(i["status"] == "pending" for i in design["issues"]))
        self.assertEqual(module.scan(self.root, ready=True)["status"], "fail")
        self.put("out/result.md", "# Result\n")
        self.assertEqual(module.scan(self.root, ready=True)["issues"], [])
        self.put("AGENTS.md", "[Broken](none.md)\n")
        self.assertEqual(module.scan(self.root)["status"], "fail")

    def test_anchor_and_unsupported_reported(self):
        self.put("a.md", "# A\n[bad](#absent)\n[[wiki]]\n")
        report = load("check_references").scan(self.root)
        self.assertEqual([i["status"] for i in report["issues"]], ["manual", "manual"])

    def test_index_is_derived(self):
        self.put("client/CONTEXT.md", "---\nstatus: active\n---\n# Client\n")
        self.put("AGENTS.md", "# Root\n")
        result = load("build_index").render(self.root)
        self.assertIn("[Client](client/CONTEXT.md) — active", result)
        self.assertNotIn("AGENTS", result)

    def test_quote_unicode_and_location(self):
        self.put("source.txt", "não funciona\nfunciona amanhã\n")
        manifest = self.put("quotes.json", json.dumps([{"source": "source.txt", "excerpt": "não funciona", "start_line": 1, "end_line": 1}]))
        module = load("check_quotes")
        self.assertEqual(module.verify(manifest), [])
        manifest.write_text(json.dumps([{"source": "source.txt", "excerpt": "funciona amanhã", "start_line": 1, "end_line": 1}]), encoding="utf-8")
        self.assertTrue(module.verify(manifest))

    def test_missing_root_rejected(self):
        with self.assertRaises(ValueError):
            load("snapshot_structure").snapshot(self.root / "missing")

    def test_symlink_cycle_not_followed(self):
        self.put("a.md", "# A")
        link = self.root / "loop"
        try:
            link.symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertIn("symlink", "\n".join(load("audit_tree").iter_tree(self.root, 4)))
        entries = load("snapshot_structure").snapshot(self.root)["entries"]
        self.assertEqual(next(e for e in entries if e["path"] == "loop")["type"], "symlink")


if __name__ == "__main__":
    unittest.main()
