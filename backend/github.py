"""Bounded, read-only GitHub access. Only two fixed hosts are ever contacted (no SSRF)."""
import os
import re
from urllib.parse import quote

import httpx

API = "https://api.github.com"
RAW = "https://raw.githubusercontent.com"
OWNER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
REPO_RE = re.compile(r"^[A-Za-z0-9._-]{1,100}$")
URL_RE = re.compile(r"^(?:https?://)?(?:www\.)?github\.com/([^/\s]+)/([^/\s#?]+)(?:[/#?].*)?$", re.I)


class RepoError(Exception):
    """User-presentable error."""


def parse_repo(text: str) -> tuple[str, str]:
    text = (text or "").strip()
    if len(text) > 200:
        raise RepoError("That input is too long to be a repository name.")
    m = URL_RE.match(text)
    if m:
        owner, repo = m.group(1), m.group(2)
    else:
        parts = text.split("/")
        if len(parts) != 2:
            raise RepoError("Use a public GitHub URL or an owner/repository identifier, e.g. tiangolo/fastapi.")
        owner, repo = parts
    repo = repo[:-4] if repo.lower().endswith(".git") else repo
    if not OWNER_RE.match(owner) or not REPO_RE.match(repo) or repo in (".", ".."):
        raise RepoError("That does not look like a valid GitHub owner/repository.")
    return owner, repo


def make_client() -> httpx.AsyncClient:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "DebtSlayer/1.0"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return httpx.AsyncClient(headers=headers, timeout=15.0, follow_redirects=False)


async def api_get(client: httpx.AsyncClient, path: str, params: dict | None = None):
    try:
        r = await client.get(f"{API}{path}", params=params)
    except httpx.HTTPError:
        raise RepoError("GitHub could not be reached. Try again in a moment.")
    if r.status_code == 404:
        raise RepoError("Repository not found. It may be private, misspelled or deleted. Only public repositories can be summoned.")
    if r.status_code in (403, 429):
        if r.headers.get("x-ratelimit-remaining") == "0" or r.status_code == 429:
            raise RepoError("The gates of GitHub are temporarily sealed (API rate limit). Set GITHUB_TOKEN or try again later.")
        raise RepoError("GitHub refused access to this repository.")
    if r.status_code == 409:
        raise RepoError("This repository is empty.")
    if r.status_code >= 400:
        raise RepoError(f"GitHub returned an unexpected response ({r.status_code}).")
    return r.json()


async def raw_get(client: httpx.AsyncClient, owner: str, repo: str, ref: str, path: str, max_bytes: int) -> str | None:
    url = f"{RAW}/{owner}/{repo}/{quote(ref, safe='')}/{quote(path)}"
    try:
        async with client.stream("GET", url, headers={"Accept": "text/plain"}) as r:
            if r.status_code != 200:
                return None
            buf = bytearray()
            async for chunk in r.aiter_bytes():
                buf += chunk
                if len(buf) > max_bytes:
                    return None
        return buf.decode("utf-8")
    except (httpx.HTTPError, UnicodeDecodeError):
        return None
