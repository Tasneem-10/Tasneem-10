import re
import html
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin

USERNAME = "Tasneem-10"
README = Path("README.md")

url = f"https://github.com/{USERNAME}"

request = Request(
    url,
    headers={"User-Agent": "Mozilla/5.0"}
)

with urlopen(request, timeout=30) as response:
    page = response.read().decode("utf-8")

# Extract achievement images from GitHub's public profile.
pattern = (
    r'<img[^>]+src="([^"]*achievements/[^"]+)"[^>]*>'
)

images = re.findall(pattern, page, re.IGNORECASE)

badges = []

for image in images:
    image = html.unescape(image)
    image = urljoin(url, image)

    if image not in badges:
        badges.append(image)

if not badges:
    raise RuntimeError(
        "No achievement images found. "
        "GitHub may have changed its page structure."
    )

badge_html = "\n".join(
    f'<img src="{image}" width="85" alt="GitHub Achievement"/>'
    for image in badges
)

content = README.read_text(encoding="utf-8")

start = "<!-- ACHIEVEMENTS:START -->"
end = "<!-- ACHIEVEMENTS:END -->"

if content.count(start) != 1 or content.count(end) != 1:
    raise RuntimeError("Achievement markers are missing or duplicated")

content = re.sub(
    re.escape(start) + r".*?" + re.escape(end),
    start + "\n" + badge_html + "\n" + end,
    content,
    flags=re.DOTALL
)

README.write_text(content, encoding="utf-8")

print(f"Updated {len(badges)} achievement images.")
