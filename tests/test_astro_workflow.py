"""Execute the workflow's actual inline checker against isolated build fixtures."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/astro.yml"
SCRIPT = textwrap.dedent(WORKFLOW.read_text().split(
    "      - name: Check sitemap, redirects, and indexing protection\n", 1
)[1].split("          python3 - <<'PY'\n", 1)[1].split("          PY\n", 1)[0])


class RedirectFixtures(unittest.TestCase):
    def check(self, source="/old/", target="/uploads/", flags="TRUE,FALSE,TRUE,TRUE",
              rules="/old/* /uploads/:splat 301", files=("uploads/2026/photo.jpg",),
              error=None, directories=(), status='301'):
        for mode in ("unset", "preview", "production"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                dist = root / "dist"
                dist.mkdir()
                production = mode == "production"
                head = "" if production else '<meta name="robots" content="noindex, nofollow">'
                (dist / "index.html").write_text(f"<html><head>{head}</head></html>")
                (dist / "robots.txt").write_text("User-agent: *\nDisallow: " + ("" if production else "/"))
                (dist / "sitemap.xml").write_text("<urlset>" + (
                    "<url><loc>https://example.com/</loc></url>" if production else "") + "</urlset>")
                for name in directories:
                    (dist / name).mkdir(parents=True)
                for name in files:
                    path = dist / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(f"<html><head>{head}</head></html>" if name.endswith(".html") else "image")
                (dist / "_redirects").write_text(rules + "\n")
                (root / "redirects.csv").write_text(
                    f"example.com{source},https://example.com{target},{status},{flags}\n")
                env = dict(os.environ)
                env.pop("SITE_ENV", None)
                if mode != "unset":
                    env["SITE_ENV"] = mode
                result = subprocess.run([sys.executable, "-c", SCRIPT], cwd=root, env=env,
                                        text=True, capture_output=True)
                output = result.stdout + result.stderr
                if error:
                    self.assertNotEqual(result.returncode, 0, output)
                    self.assertIn(error, output)
                else:
                    self.assertEqual(result.returncode, 0, output)

    def test_splat_with_nested_files_without_index(self):
        self.check()

    def test_missing_prefix(self):
        self.check(files=(), error="Redirect target prefix missing")

    def test_csv_missing_prefix_independently(self):
        self.check(target="/missing/", error="Redirect target missing")

    def test_empty_prefix(self):
        self.check(files=("uploads-other/photo.jpg",), directories=("uploads",),
                   error="Redirect target prefix missing")

    def test_exact_directory_still_requires_index(self):
        self.check(flags="TRUE,FALSE,FALSE,FALSE", source="/old",
                   rules="/old /uploads/ 301", error="Redirect target missing")

    def test_exact_directory_with_index(self):
        self.check(flags="TRUE,FALSE,FALSE,FALSE", source="/old",
                   rules="/old /uploads/ 301", files=("uploads/index.html",))

    def test_subpath_without_suffix_still_requires_index(self):
        self.check(flags="TRUE,FALSE,TRUE,FALSE",
                   rules="/old/* /uploads/ 301", error="Redirect target missing")

    def test_slashless_subpath_additional_exact_target(self):
        self.check(source="/old", target="/uploads",
                   rules="/old /uploads 301\n/old/* /uploads/:splat 301",
                   error="Redirect target missing")

    def slash(self, **overrides):
        args = dict(source="/contact", target="/contact/", flags="TRUE,FALSE,FALSE,FALSE",
                    rules="/contact /contact/ 301", files=("contact/index.html",))
        args.update(overrides)
        self.check(**args)

    def test_slash_directory_301(self):
        self.slash()

    def test_slash_wrong_status(self):
        self.slash(status="302", rules="/contact /contact/ 302",
                   error="HTML page shadows redirect source")

    def test_slash_missing_directory(self):
        self.slash(files=(), error="Redirect target missing")

    def test_slash_flat_html_is_still_shadow(self):
        self.slash(files=("contact.html", "contact/index.html"),
                   error="HTML page shadows redirect source")

    def test_slash_different_target_is_shadow(self):
        self.slash(target="/other/", rules="/contact /other/ 301",
                   files=("contact/index.html", "other/index.html"),
                   error="HTML page shadows redirect source")

    def test_slash_query_is_not_exception(self):
        self.slash(target="/contact/?x=1", flags="FALSE,FALSE,FALSE,FALSE",
                   rules="/contact /contact/?x=1 301",
                   error="HTML page shadows redirect source")

    def test_slash_csv_mismatch_is_not_exception(self):
        self.slash(target="/other/", error="HTML page shadows redirect source")

    def test_slash_wildcard_is_still_shadow(self):
        self.slash(source="/contact/", target="/other/",
                   flags="TRUE,FALSE,TRUE,FALSE", rules="/contact/* /other/ 301",
                   error="HTML page shadows redirect source")

    def test_reverse_slash_is_still_shadow(self):
        self.slash(source="/contact/", target="/contact", rules="/contact/ /contact 301",
                   error="HTML page shadows redirect source")

    def test_exact_self_redirect_still_fails(self):
        self.slash(target="/contact", rules="/contact /contact 301",
                   error="source and target would redirect to the same URL path")

    def test_real_shadow(self):
        self.check(files=("uploads/photo.jpg", "old/index.html"),
                   error="HTML page shadows redirect source")


if __name__ == "__main__":
    unittest.main()
