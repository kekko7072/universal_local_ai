"""Check llms.txt and the agent skill: format, size and links.

Links to this repository are checked against the working tree, so a new file
passes before it is on main. Pass --online to request the other links too.
"""

import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OWN = "https://raw.githubusercontent.com/kekko7072/universal_local_ai/main/"
LINK = re.compile(r"\]\((https?://[^)\s]+)\)")


def check(root: Path = ROOT, online: bool = False) -> list[str]:
    errors = []
    llms = (root / "llms.txt").read_text(encoding="utf-8")
    if not re.match(r"# .+\n\n> .+\n", llms):
        errors.append("llms.txt must start with a title and a one-line summary")

    links = set(LINK.findall(llms))
    for skill in sorted((root / "skills").glob("*/SKILL.md")):
        text = skill.read_text(encoding="utf-8")
        header = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
        if not header:
            errors.append(f"{skill.parent.name}: missing name and description header")
            continue
        if header[1] != skill.parent.name:
            errors.append(f"{skill.parent.name}: name must match its folder")
        if len(header[2]) > 1024:
            errors.append(f"{skill.parent.name}: description is over 1024 characters")
        if OWN + skill.relative_to(root).as_posix() not in links:
            errors.append(f"llms.txt does not link to {skill.parent.name}")
        links.update(LINK.findall(text))

    for link in sorted(links):
        if link.startswith(OWN):
            if not (root / link.removeprefix(OWN)).is_file():
                errors.append(f"missing file: {link}")
        elif online and "raw.githubusercontent.com" in link:
            try:
                urllib.request.urlopen(link, timeout=20).close()
            except OSError as error:
                errors.append(f"{link}: {error}")
    return errors


if __name__ == "__main__":
    problems = check(online="--online" in sys.argv)
    for problem in problems:
        print(f"::error::{problem}")
    sys.exit(bool(problems))
