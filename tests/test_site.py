"""Unit tests for content and templates, followed by build and asset checks."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import re
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit, parse_qs

from lxml import html, etree
from PIL import Image
from pypdf import PdfReader

import build
from validation import validate_content, validate_redirects
from tools.export_offline import export


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "dist"
DESIGN = ROOT / "design"
REDIRECTS = json.loads((ROOT / "redirects.json").read_text(encoding="utf-8"))


def document(path):
    return html.fromstring(path.read_bytes().decode("utf-8"))


class TestContent(unittest.TestCase):
    def setUp(self):
        self.data = deepcopy(build.data)

    def test_valid_content(self):
        validate_content(self.data)

    def test_duplicate_reserved_and_invalid_slugs(self):
        for slug in ["ai", "project", "smart-brief", "bad slug", "test/../../", 'x"onclick']:
            with self.subTest(slug=slug), self.assertRaises(ValueError):
                self.data["services"][-1]["id"] = slug
                validate_content(self.data)

    def test_workflows_have_scope(self):
        self.data["services"][2]["scope"] = []
        with self.assertRaises(ValueError):
            validate_content(self.data)

    def test_profile_links_must_use_expected_host(self):
        for value in ["https://github.com.wrong.test/", "https://github.com@example.org/a", "javascript:void(0)"]:
            self.data["github"] = value
            with self.assertRaises(ValueError):
                validate_content(self.data)

    def test_document_stays_in_public_folder(self):
        for path in ["/../demo.pdf", "/dev.html", "//example.org/app.pdf", "/test.pdf#data"]:
            self.data["example"]["path"] = path
            with self.assertRaises(ValueError):
                validate_content(self.data)

    def test_email_is_optional_and_validated(self):
        for address in ["team@example.org", "", "demo+sales@us.example.org"]:
            self.data["contact_email"] = address
            validate_content(self.data)
        for address in ["abc", "team@example.org?bcc=other", "abc@example.org\r\ncc:there", 'x"@org.name']:
            self.data["contact_email"] = address
            with self.assertRaises(ValueError):
                validate_content(self.data)

    def test_contact_channels(self):
        with patch.object(build, "email", ""):
            contact = build.contact()
            self.assertNotIn("mailto:", contact)
            self.assertIn("Open LinkedIn", contact)
        with patch.object(build, "email", "demo@example.org"):
            contact = build.contact()
            self.assertIn('href="mailto:demo@example.org"', contact)
            self.assertIn('id="email-draft"', contact)
            self.assertIn("https://www.linkedin.com", contact)

    def test_local_and_anchor_links(self):
        for route, actual in [("", "/"), ("about", "/about/"), ("#story", "#story"),
                              ("/contact/?topic=itsm", "/contact/?topic=itsm")]:
            self.assertEqual(html.fromstring(build.link(route, "Test")).get("href"), actual)

    def test_text_escaping(self):
        self.data["example"]["app"] = 'Reports & <Review>'
        with patch.object(build, "sample", self.data["example"]):
            result = build.example(True)
            self.assertIn('Reports &amp; &lt;Review&gt;', result)
            self.assertNotIn('<Review>', result)

    def test_redirects_reject_loops_missing_paths_and_anchors(self):
        for key, dest in [("about", "/"), ("bad", "/absent/"), ("old", "/services/#absent"),
                          ("../write", "/about/"), ("old", "//outside.test"), ("old", "/404/")]:
            with self.subTest(source=key, dest=dest), self.assertRaises(ValueError):
                validate_redirects({key: dest}, build.pages)


class TestOutput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {f: document(f) for f in SITE.rglob("*.html")}
        cls.primary = {f: doc for f, doc in cls.pages.items() if doc.xpath("//main")}
        cls.topics = cls.pages[SITE / "contact/index.html"].xpath("//option/@value")

    def test_build_matches_checked_in_html(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            (out / build.sample["path"][1:]).touch()
            with patch.object(build, "dist", out):
                build.build()
            generated = {p.relative_to(out): p.read_bytes() for p in out.rglob("*.html")}
            committed = {p.relative_to(SITE): p.read_bytes() for p in self.pages}
            self.assertEqual(generated.keys(), committed.keys())
            for path in generated:
                self.assertTrue(generated[path] == committed[path], f"Rebuild {path}")

    def test_page_structure_and_metadata(self):
        self.assertEqual(len(self.primary), 8)
        titles = set()
        for path, doc in self.primary.items():
            with self.subTest(path=path):
                self.assertEqual(doc.get("lang"), "en")
                self.assertEqual(len(doc.xpath("//main//h1")), 1)
                self.assertEqual(len(doc.xpath("//meta[@name='description']/@content")), 1)
                self.assertIn("#main", doc.xpath("//a/@href"))
                self.assertTrue(doc.xpath("//img[@alt]") == doc.xpath("//img"))
                self.assertTrue(doc.xpath("//a[@target='_blank' and not(contains(@rel,'noopener'))]") == [])
                headings = [int(el.tag[1]) for el in doc.xpath("//h1|//h2|//h3")]
                self.assertTrue(all(b <= a+1 for a,b in zip(headings,headings[1:])))
                ids = doc.xpath("//@id")
                self.assertEqual(len(ids), len(set(ids)))
                self.assertTrue(set(doc.xpath("//@aria-controls|//label/@for")).issubset(ids))
                titles.add(doc.xpath("string(//title)"))
        self.assertEqual(len(titles), 8)

    def test_all_internal_destinations(self):
        total = 0
        for path, doc in self.pages.items():
            for ref in doc.xpath("//@href|//@src"):
                uri = urlsplit(ref)
                if uri.scheme:
                    self.assertIn(uri.scheme, {"https", "mailto"})
                    continue
                self.assertFalse(uri.netloc)
                dest = SITE / uri.path.lstrip("/") if uri.path else path
                if dest.is_dir():
                    dest /= "index.html"
                self.assertTrue(dest.is_file() and SITE in dest.resolve().parents, (path,ref))
                if uri.fragment:
                    self.assertIn(uri.fragment, self.pages[dest].xpath("//@id"), (path,ref))
                if uri.query:
                    self.assertIn(parse_qs(uri.query)["topic"][0], self.topics)
                total += 1
        print(f"Validated {total} internal HTML references")
        self.assertGreater(total, 300)

    def test_all_redirects_and_no_orphans(self):
        self.assertEqual(len(self.pages), len(self.primary)+len(REDIRECTS))
        for key, dest in REDIRECTS.items():
            doc = self.pages[SITE / key / "index.html"]
            self.assertEqual(doc.xpath("//a/@href"), [dest])
            self.assertEqual(doc.xpath("//meta[@http-equiv='refresh']/@content"), ["0;url="+dest])

    def test_theme_and_script_dependencies(self):
        refs = re.findall(r'url\([\'"]?([^\'")]+)', (SITE / "office.css").read_text(encoding="utf-8"))
        self.assertGreater(len(refs), 7)
        for ref in refs:
            self.assertTrue((SITE / ref).is_file(), ref)
        for file in ["office.js", "studio.js"]:
            for ref in re.findall(r"(?:from |import\()['\"]\./([^'\"]+)", (SITE/file).read_text(encoding="utf-8")):
                self.assertTrue((SITE / ref).is_file(), ref)

    def test_logo_preserved(self):
        mark = (SITE / "art/mark.svg").read_bytes()
        self.assertEqual(sha256(mark).hexdigest(), "43e90be2d23adc8dc4dfcdb14eab98b8c961e9bef9c6dd62b779e8fa08d57232")
        favicon = etree.parse(str(SITE / "art/icon.svg")).getroot()
        self.assertEqual(etree.fromstring(mark)[0].get("d"), favicon[0].get("d"))

    def test_service_and_topic_coverage(self):
        self.assertCountEqual(self.topics, ["project","smart-brief"]+[s['id'] for s in build.services])
        home = self.pages[SITE/"index.html"]
        self.assertEqual(len(home.xpath("//main/section")), 6)
        self.assertEqual(len(home.xpath("//details")), len(build.data["questions"]))
        for page in [home,self.pages[SITE/"services/index.html"]]:
            self.assertEqual(page.xpath("//button/@data-key"), ["itsm","csm","spm","irm"])
        for page in [home,self.pages[SITE/"solutions/index.html"]]:
            self.assertEqual(len(page.xpath("//div[@class='fragment']")), 3)

    def test_pdf_and_disclosure(self):
        reader = PdfReader(SITE / build.sample["path"][1:])
        self.assertEqual(len(reader.pages), 1)
        self.assertEqual(reader.metadata.author, "Servieon Labs")
        text = ' '.join(reader.pages[0].extract_text().split())
        for expected in ["Fictional application", build.sample["app"], "not generated Smart Brief output"]:
            self.assertIn(expected, text)
        for item in build.sample["components"]:
            self.assertIn(item["title"], text)
            self.assertIn(item["description"], text)
        self.assertFalse(reader.attachments)

    def test_character_inventory_and_origins(self):
        characters = DESIGN / "characters"
        counts = {"01-Characters":22, "02-Poses":39, "03-Layers":105, "04-Reconstructions":4}
        for group, count in counts.items():
            self.assertEqual(len(list((characters / group).rglob("*.png"))), count)
        for item in json.loads((characters/"Layer-Map.json").read_text(encoding="utf-8")):
            reference = item["layer"] or item["render"]
            self.assertTrue((characters / reference).is_file(), item)
        for old, new in json.loads((DESIGN/"original-paths.json").read_text(encoding="utf-8")).items():
            self.assertTrue((ROOT/new).is_file(), old)
            self.assertFalse((ROOT/old).exists(), old)
        self.assertFalse((SITE / "design").exists())

    def test_asset_integrity(self):
        count = 0
        for directory in [SITE, DESIGN]:
            for image in directory.rglob("*"):
                if image.suffix.lower() not in {".png",".jpg",".webp"}:
                    continue
                with Image.open(image) as im:
                    im.load()
                    if DESIGN/"characters" in image.parents:
                        self.assertIn("A", im.getbands(), image)
                count += 1
        print(f"Decoded {count} images")
        self.assertGreaterEqual(count, 170)

    def test_offline_export(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)/"offline"
            export(out)
            self.assertEqual(len(list(out.rglob("*.html"))), 8)
            for f in out.rglob("*.html"):
                doc = document(f)
                for ref in doc.xpath("//@href|//@src"):
                    uri = urlsplit(ref)
                    if uri.scheme:
                        continue
                    dest = (f.parent / uri.path).resolve() if uri.path else f
                    self.assertTrue(dest.is_file() and out in dest.parents, (f,ref))
                    if uri.fragment:
                        self.assertIn(uri.fragment, document(dest).xpath("//@id"))
