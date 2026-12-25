# Website validation

The baseline was validated on 24 December 2026. All 53 checks passed. The browser suite ran in the managed Chromium preview against the staged website. Its local Playwright launcher is provided to repeat the same browser checks on another machine.

| Suite | Passed | Coverage |
| --- | ---: | --- |
| Node.js unit tests | 10 | IST rollover, clock hand angles, keyboard selection, enquiry routing, safe email formatting and clipboard fallback |
| Python unit tests | 10 | Input validation, paths, markup escaping, redirects and contact channels |
| Python build and asset tests | 11 | Deterministic HTML generation, headings, links, metadata, IDs, logo, document contents, full asset inventory, image decoding and portable export |
| Browser tests | 22 | Eight layout tests at seven widths each plus 14 interaction and fallback checks |

The build validated 8 main pages, 40 legacy redirect pages and 332 internal HTML references. All 210 raster images decoded. The original Stellar logo matched its stored fingerprint. The optional PDF generator was also run separately and the extracted text matched the supplied illustration.

## Repeat the checks

Use Python 3.12, Node.js 20 or later and the packages in [requirements-test.txt](../requirements-test.txt). Run commands from the repository root.

```sh
python build.py
python -m pip install -r requirements-test.txt
python -m playwright install chromium
python tools/check.py
```

Run individual suites with `node --test tests/logic.test.js`, `python -m unittest discover -s tests -v` or `python tests/browser_checks.py`. An existing Chromium executable can be selected with the `CHROMIUM_PATH` environment variable.

The browser runner stages the current site and portable export in a temporary directory and serves them on loopback. It uses the same [browser.js](../tests/browser.js) checks as the preview. The viewport widths are 320, 390, 768, 860, 861, 1440 and 1920 CSS pixels. Clipboard calls are simulated to exercise success and failure without sending a message.

## Scope and manual checks

The suite checks internal links and the expected external profile hosts. It does not sign in to external accounts, send an enquiry, run Smart Brief in ServiceNow or test a live customer instance. Test on real devices and review the business details, approved sample PDF, contact destination and artwork permissions before a public launch.
