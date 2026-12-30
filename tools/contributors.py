"""Read public GitHub profile IDs from main, including recent merge authors."""

import json
import re
from urllib.request import urlopen

API = "https://api.github.com/repos/enescingoz/awesome-n8n-templates/commits"


def profiles():
    # Pin subsequent pages to the same commit even if another PR lands mid-build.
    ref = "main"
    users = {}
    page = 1
    while True:
        with urlopen(f"{API}?sha={ref}&per_page=100&page={page}", timeout=15) as response:
            commits = json.load(response)
        if not commits:
            break
        if page == 1:
            ref = commits[0]["sha"]
            if not re.fullmatch("[0-9a-f]{40}", ref):
                raise ValueError("Invalid GitHub revision")
        for commit in commits:
            author = commit["author"]
            if author and author["type"] == "User":
                users.setdefault(author["id"], author["login"])
        if len(commits) < 100:
            break
        page += 1
    return sorted(users.items(), key=lambda pair: pair[1].lower())


def avatars(users):
    lines = ['<p align="center">']
    seen = set()
    for uid, login in users:
        if not isinstance(uid, int) or uid <= 0 or not re.fullmatch("[a-zA-Z0-9-]+", login):
            raise ValueError("Invalid GitHub author")
        if uid in seen:
            raise ValueError("Repeated GitHub author")
        seen.add(uid)
        lines.append(
            f'  <a href="https://github.com/{login}"><img src="https://avatars.githubusercontent.com/u/{uid}?s=80" width="40" height="40" alt="@{login}" title="@{login}" /></a>'
        )
    lines.append("</p>")
    return "\n".join(lines)
