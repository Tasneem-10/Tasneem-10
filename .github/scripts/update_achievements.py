import re
import html
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from bs4 import BeautifulSoup

USERNAME = "Tasneem-10"
README = Path("README.md")

url = f"https://github.com/{USERNAME}"

request = Request(
    url,
    headers={
        "User-Agent": "Mozilla/5.0",
        "Accept": "text/html"
    }
)

with urlopen(request, timeout=30) as response:
    page = response.read().decode("utf-8")

soup = BeautifulSoup(page, "html.parser")

badges = []
seen = set()

# Find achievement links rather than relying on image paths.
for link in soup.select('a[href*="achievement="]'):

    image = link.find("img")

    if not image:
        continue

    src = image.get("src", "")

    if not src:
        continue

    image_url = urljoin(url, html.unescape(src))
    achievement_url = urljoin(url, link.get("href", ""))

    if achievement_url in seen:
        continue

    seen.add(achievement_url)

    name = image.get("alt", "GitHub Achievement")

    badges.append(
        f'<a href="{html.escape(achievement_url, quote=True)}">'
        f'<img src="{html.escape(image_url, quote=True)}" '
        f'width="85" alt="{html.escape(name, quote=True)}"/>'
        f'</a>'
    )

if not badges:
    raise RuntimeError(
        "No achievements detected. "
        "Check whether GitHub exposes achievement links "
        "in the public profile HTML."
    )

content = README.read_text(encoding="utf-8")

start = "<!-- ACHIEVEMENTS:START -->"
end = "<!-- ACHIEVEMENTS:END -->"

if content.count(start) != 1 or content.count(end) != 1:
    raise RuntimeError("Achievement markers are missing or duplicated")

badge_html = "\n".join(badges)

content = re.sub(
    re.escape(start) + r".*?" + re.escape(end),
    lambda match: start + "\n" + badge_html + "\n" + end,
    content,
    flags=re.DOTALL
)

README.write_text(content, encoding="utf-8")

print(f"Successfully detected {len(badges)} achievements.")
