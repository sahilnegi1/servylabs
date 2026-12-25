"""Input checks shared by the static site build and the test suite."""
import re
from urllib.parse import urlsplit

SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
EMAIL = re.compile(r"[a-zA-Z0-9._+-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,}")


def validate_content(data):
    email = data.get("contact_email", "")
    if not isinstance(email, str) or (email and not EMAIL.fullmatch(email)):
        raise ValueError("Enter a company email address or leave contact_email empty")
    for key, hosts in [("linkedin", {"www.linkedin.com", "linkedin.com"}), ("github", {"github.com"})]:
        profile = urlsplit(data[key])
        if profile.scheme != "https" or profile.netloc not in hosts or not profile.path.strip("/"):
            raise ValueError(f"Check {key} URL")
    ids = [service["id"] for service in data["services"]]
    if len(ids) != len(set(ids)) or any(not SLUG.fullmatch(i) or i in {"project", "smart-brief"} for i in ids):
        raise ValueError("Service IDs must be unique URL slugs")
    if ids[:2] != ["ai", "development"] or not ids[2:]:
        raise ValueError("Start with AI and development, followed by the ServiceNow modules")
    for module in data["services"][2:]:
        if not module.get("steps") or not module.get("scope"):
            raise ValueError("Each module needs a workflow and configuration scope")
    if not re.fullmatch(r"/[a-zA-Z0-9_-]+\.pdf", data["example"]["path"]):
        raise ValueError("The sample PDF must be a local file at the site root")
    if not data["example"]["components"]:
        raise ValueError("A Smart Brief example needs at least one component")


def validate_redirects(redirects, pages):
    for source, target in redirects.items():
        if source in pages or not all(SLUG.fullmatch(part) for part in source.split("/")):
            raise ValueError(f"Invalid or overlapping old route {source!r}")
        url = urlsplit(target)
        path = url.path.strip("/")
        if (not re.fullmatch(r"/(?:[a-z0-9-]+/)?(?:#[a-z0-9-]+)?", target)
                or path not in pages or path == "404"):
            raise ValueError(f"Invalid redirect target {target!r}")
        if url.fragment and f'id="{url.fragment}"' not in pages[path][1]:
            raise ValueError(f"Missing destination anchor in {target!r}")
