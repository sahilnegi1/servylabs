# Servieon Labs

Servieon Labs builds AI agents, custom applications and workflow automation on ServiceNow. This repository contains the complete company website, its paper office artwork, the original Stellar mark, the interactive 3D logo, its build tools and the automated tests.

**Start here** · [Website](dist/index.html) · [Content](content.json) · [Theme](dist/office.css) · [Character index](design/CTM-Character-Index.png) · [Design review](docs/Design-Review.md) · [Validation](docs/Validation.md)

## Run locally

Use Python 3.12 and Node.js 20 or newer for development. The checked-in website can be served immediately. Its static build uses only the Python standard library.

```sh
git clone https://github.com/sahilnegi1/servylabs.git
cd servylabs
python build.py
python -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Open [the local website](http://127.0.0.1:8080/). On systems that use `python3` or the Windows launcher `py`, substitute that executable for `python`.

To create a portable version for a meeting, run `python tools/export_offline.py`. Open `offline/index.html` directly. The export uses relative links, an embedded SVG mask and a local 3D renderer. Online profiles still require internet access. The generated offline folder can be recreated at any time.

## Website structure

| Route | What a visitor can do |
| --- | --- |
| `/` | Explore Smart Brief, compare workflows, learn about the company and read five FAQs |
| `/solutions/` | Review a fictional app’s fields and compare them with the example technical design PDF |
| `/services/` | Explore agentic AI, custom development, ITSM, CSM, SPM and IRM |
| `/about/` | Learn about the company, its first product, project approach and founder |
| `/contact/` | Select an enquiry topic and prepare a message |
| `/privacy-policy/` and `/terms/` | Review data handling and product disclosures |
| `/404.html` | Return to the homepage from a missing address |

The 40 old addresses in [redirects.json](redirects.json) use a static redirect page and a regular fallback link. If you reuse an old path, remove its redirect first. Keep existing service fragments such as `/services/#irm` and enquiry links such as `/contact/?topic=smart-brief` stable.

## Editing guide

| File or folder | Responsibility |
| --- | --- |
| [build.py](build.py) | Shared header, footer, navigation, sections and page templates |
| [content.json](content.json) | Public profile links, optional contact email, example metadata, service scenarios and FAQs |
| [validation.py](validation.py) | Validates settings, local document paths, service IDs and redirects |
| [dist/office.css](dist/office.css) | Typography, responsive layout, colours, paper textures, motion and print styling |
| [dist/office.js](dist/office.js) | Navigation, clock updates, theme, interactive sections, contact and 3D initialization |
| [dist/logic.js](dist/logic.js) | Pure clock, keyboard and enquiry helpers with unit tests |
| [dist/studio.js](dist/studio.js) | Stellar geometry, lighting, pointer and keyboard input, and 2D fallback |
| [dist/three.js](dist/three.js) | Vendored Three.js renderer |
| [dist/art](dist/art) and [dist/fonts](dist/fonts) | Optimized images, logo and local fonts used by the website |
| [design](design/README.md) | Full PNG collection, layers, animation poses, scene artwork and original asset map |
| [tests](tests) and [tools](tools) | Automated tests, browser fixtures, offline export and validation runner |

The HTML in `dist` is generated. Edit its inputs, run `python build.py` and commit the generated pages with your source changes. The CSS, JavaScript, images, fonts and PDF in `dist` are maintained directly. Do not delete that directory before building.

## Design and interaction

The homepage places a paper reception scene beside a direct description of ServiceNow AI automation. The business story continues through Smart Brief, workflow examples, a company introduction, FAQs and a project enquiry. The About page uses a navy background and an interactive version of the Stellar logo. Its standard SVG is [mark.svg](dist/art/mark.svg).

- Change the shared CSS variables in `office.css` for coordinated light and dark themes. The browser stores the theme choice under `sl-office`.
- Keep header breakpoints and the JavaScript media query aligned. Desktop navigation starts at 861 CSS pixels.
- Each clock hand uses the same timestamp, displayed in India Standard Time. The clock pauses on a hidden tab.
- The 3D logo responds to pointer drags and arrow keys. The page respects reduced motion and leaves vertical scrolling available on phones.
- Service tabs update the URL fragment and use the selected module in the enquiry link. Without JavaScript the modules and document examples remain readable.

## Smart Brief and contact

Smart Brief reads selected custom app metadata including tables, Business Rules and Script Includes. It uses Now Assist Skill Kit and agentic AI to produce a technical design PDF inside the customer's configured ServiceNow instance.

This repository contains the marketing site and a manually written [illustrative PDF](dist/Smart-Brief-Illustrative-Example.pdf). No ServiceNow credentials, application source from a customer instance, customer records or production AI backend are needed to run it.

For the current illustrative PDF, install the optional packages with `python -m pip install -r requirements-pdf.txt`, then run `python example_pdf.py`. Check the result before committing it. The template fits three components and up to three fields per component. To publish a real output, first approve and redact the document, including its metadata. Update the example, captions, disclosures and tests in the same change.

An empty `contact_email` keeps enquiries on LinkedIn. To enable email, enter a monitored business address in [content.json](content.json) and rebuild. The website prepares a draft locally and opens the visitor’s email app for review. Sending stays under the visitor’s control. This static site has no lead database or automatic email delivery.

## Test and release

From a virtual environment with Python 3.12, run the following commands.

```sh
python -m pip install -r requirements-test.txt
python -m playwright install chromium
python tools/check.py
```

The runner checks JavaScript syntax, unit behaviour, generated pages, links, images, the PDF and responsive interactions. See [validation details](docs/Validation.md) for individual commands and coverage.

For deployment, set the static output directory to **dist** and the optional build command to `python build.py`. Host it at the domain root with directory indexes and a custom 404 page. Keep the editable art archive, test fixtures and local configuration outside the published directory. Repository updates and website publishing are separate operations.

For future upgrades, branch from main, update the source and tests together, regenerate HTML, run the checks and review the resulting changes before merging. Preserve real customer data outside this project. Review the [design checklist](docs/Design-Review.md) before a public launch. Font and renderer licences are in [NOTICE.txt](dist/NOTICE.txt).
