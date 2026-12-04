"""Deterministic, bounded, read-only repository analysis. Code owns the facts."""
import asyncio
import json
import re
from collections import Counter
from collections.abc import AsyncIterator
from pathlib import PurePosixPath

from . import github
from .models import Finding, Scope, Threat

SOURCE_EXT = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".kt", ".rb", ".php", ".c", ".cc", ".cpp",
    ".h", ".hpp", ".cs", ".swift", ".scala", ".sh", ".vue", ".svelte", ".dart", ".lua", ".ex", ".exs",
}
EXCLUDED_DIRS = {
    "node_modules", "vendor", "third_party", "third-party", "dist", "build", ".git", "target", "__pycache__",
    ".next", ".venv", "venv", "site-packages", "generated", "__generated__", "bower_components", "pods",
    "deps", ".yarn", "coverage", "external", "extern", "thirdparty",
}
LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "cargo.lock", "gemfile.lock",
             "composer.lock", "go.sum", "uv.lock"}
GENERATED_HINTS = (".min.", ".generated.", ".pb.go", "_pb2.py", ".g.dart", ".d.ts", ".bundle.", "_generated.")
TEST_RE = re.compile(r"(^|/)(tests?|__tests__|spec|specs|e2e)(/|$)|(^|/)test_[^/]*\.py$|_test\.(py|go|rs)$|\.(test|spec)\.[jt]sx?$|Test\.java$|_spec\.rb$", re.I)
CI_TEST_RE = re.compile(r"\b(pytest|npm (run )?test|yarn test|pnpm test|go test|cargo test|mvn test|gradle test|jest|vitest|rspec|tox|make test|unittest|ctest|dotnet test)\b", re.I)
DOC_NAMES = {"readme", "readme.md", "readme.rst", "readme.txt", "contributing.md", "changelog.md", "security.md",
             "code_of_conduct.md", "architecture.md", "license", "license.md"}
MARKER_RE = re.compile(r"\b(TODO|FIXME)\b")
MANIFESTS = {"package.json", "requirements.txt", "pyproject.toml", "go.mod", "cargo.toml", "pom.xml",
             "build.gradle", "gemfile", "composer.json", "setup.py", "pipfile"}

MAX_FILES = 70
MAX_FILE_BYTES = 250_000
MAX_TOTAL_BYTES = 6_000_000
LARGE_LINES = 500
HUGE_LINES = 1000


def _is_excluded(path: str) -> bool:
    p = PurePosixPath(path)
    if any(part.lower() in EXCLUDED_DIRS for part in p.parts[:-1]):
        return True
    name = p.name.lower()
    return name in LOCKFILES or any(h in name for h in GENERATED_HINTS)


def _fmt_ev(items: list[str], n: int = 5) -> list[str]:
    return items[:n]


async def analyse(repo_input: str) -> AsyncIterator[dict]:
    """Yields progress events, then a final {'type': 'analysis', ...}."""
    owner, repo = github.parse_repo(repo_input)
    full = f"{owner}/{repo}"

    def prog(stage, status, message, discovery=None):
        return {"type": "progress", "stage": stage, "status": status, "message": message, "discovery": discovery}

    yield prog("enter", "active", f"Opening the gates of {full}…")
    async with github.make_client() as client:
        meta = await github.api_get(client, f"/repos/{owner}/{repo}")
        if meta.get("private"):
            raise github.RepoError("Only public repositories can be summoned.")
        branch = meta.get("default_branch") or "main"
        full = meta.get("full_name", full)
        yield prog("enter", "done", f"Gate open. Default branch: {branch}.",
                   f"{meta.get('stargazers_count', 0):,} stars · primary language {meta.get('language') or 'unknown'}")

        # --- scrolls: tree + commits
        yield prog("scrolls", "active", "Reading ancient scrolls (file tree and commit history)…")
        tree_task = asyncio.create_task(github.api_get(client, f"/repos/{owner}/{repo}/git/trees/{branch}", {"recursive": "1"}))
        commits_task = asyncio.create_task(github.api_get(client, f"/repos/{owner}/{repo}/commits", {"per_page": "100"}))
        tree = await tree_task
        try:
            commits = await commits_task
        except github.RepoError:
            commits = []
        blobs = [t for t in tree.get("tree", []) if t.get("type") == "blob"]
        paths = [b["path"] for b in blobs]
        src_all = [b for b in blobs if PurePosixPath(b["path"]).suffix.lower() in SOURCE_EXT]
        src = [b for b in src_all if not _is_excluded(b["path"])]
        ref = commits[0]["sha"] if commits and isinstance(commits, list) else branch
        yield prog("scrolls", "done", f"{len(paths):,} files catalogued, {len(src):,} are first-party source.",
                   f"{len(paths):,} files in tree · {len(src):,} source files after exclusions")

        # --- ruins: sample + fetch files
        yield prog("ruins", "active", "Investigating the ruins (sampling source files)…")
        cand = [b for b in src if 0 < b.get("size", 0) <= MAX_FILE_BYTES]
        cand.sort(key=lambda b: -b.get("size", 0))
        # Largest files first (to find oversized modules), then an even spread of the rest.
        head = cand[: MAX_FILES // 2]
        rest = cand[MAX_FILES // 2:]
        step = max(1, len(rest) // max(1, MAX_FILES - len(head)))
        chosen = head + rest[::step][: MAX_FILES - len(head)]
        total = 0
        picked = []
        for b in chosen:
            if total + b["size"] > MAX_TOTAL_BYTES:
                continue
            total += b["size"]
            picked.append(b)

        sem = asyncio.Semaphore(12)

        async def fetch(b):
            async with sem:
                return b["path"], await github.raw_get(client, owner, repo, ref, b["path"], MAX_FILE_BYTES)

        contents = dict(await asyncio.gather(*(fetch(b) for b in picked)))
        contents = {k: v for k, v in contents.items() if v is not None}

        # CI workflow files for test commands
        wf_paths = [p for p in paths if p.startswith(".github/workflows/") and p.endswith((".yml", ".yaml"))][:6]
        wf = await asyncio.gather(*(github.raw_get(client, owner, repo, ref, p, 100_000) for p in wf_paths))
        ci_hits = [p for p, t in zip(wf_paths, wf) if t and CI_TEST_RE.search(t)]

        # package.json dependencies
        pkg_deps = None
        if "package.json" in paths:
            txt = await github.raw_get(client, owner, repo, ref, "package.json", 100_000)
            try:
                pj = json.loads(txt or "")
                pkg_deps = (len(pj.get("dependencies", {})), len(pj.get("devDependencies", {})))
            except (ValueError, AttributeError):
                pkg_deps = None

        yield prog("ruins", "done", f"{len(contents)} source files read, {sum(len(v) for v in contents.values()) // 1024} KB inspected.",
                   f"{len(contents)} files sampled (largest files first, then an even spread)")

    # --- energy: deterministic measurements
    yield prog("energy", "active", "Measuring dark energy…")
    findings: list[Finding] = []

    # Unfinished work
    marker_counts: Counter = Counter()
    locations: list[str] = []
    for path, text in contents.items():
        for i, line in enumerate(text.splitlines(), 1):
            if MARKER_RE.search(line):
                marker_counts[path] += 1
                if len(locations) < 40:
                    locations.append(f"{path}:{i}")
    n_markers = sum(marker_counts.values())
    top_marker_files = [f"{p} ({c} markers)" for p, c in marker_counts.most_common(5)]
    findings.append(Finding(
        id="unfinished-work", category="Unfinished work", title="TODO / FIXME markers",
        measurement=f"{n_markers} marker{'s' if n_markers != 1 else ''} in {len(marker_counts)} of {len(contents)} sampled files",
        value=n_markers,
        explanation="Lines containing a TODO or FIXME marker in the sampled source files. Detected markers are not confirmed technical debt.",
        evidence=_fmt_ev(top_marker_files) + [f"e.g. {l}" for l in locations[:3]],
        method="Case-sensitive word match for TODO and FIXME on each line of the sampled files.",
        limitations=f"Counts cover only the {len(contents)} sampled files, not the whole repository.",
        concern=n_markers >= 10,
    ))

    # Large files
    line_counts = {p: t.count("\n") + (1 if t and not t.endswith("\n") else 0) for p, t in contents.items()}
    big = sorted(((c, p) for p, c in line_counts.items() if c >= LARGE_LINES), reverse=True)
    huge = [x for x in big if x[0] >= HUGE_LINES]
    max_lines = max(line_counts.values(), default=0)
    findings.append(Finding(
        id="large-files", category="Source file size", title="Oversized source files",
        measurement=(f"{len(big)} file{'s' if len(big) != 1 else ''} over {LARGE_LINES} lines; largest {max_lines:,} lines"
                     if contents else "unavailable"),
        value=len(big), available=bool(contents),
        explanation="Long files can indicate modules doing too much. They are maintainability indicators, not proof of poor architecture.",
        evidence=_fmt_ev([f"{p} ({c:,} lines)" for c, p in big]),
        method=f"Line counts of sampled first-party source files; generated, vendored and lockfiles excluded. Threshold {LARGE_LINES} lines.",
        limitations="Only sampled files were measured; the largest-by-size files were prioritised.",
        concern=len(huge) >= 1 and len(big) >= 2 or len(big) >= 4,
    ))

    # Testing indicators
    test_files = [p for p in paths if TEST_RE.search(p) and not _is_excluded(p)]
    findings.append(Finding(
        id="testing", category="Testing indicators", title="Recognised test files and CI test commands",
        measurement=f"{len(test_files)} test file{'s' if len(test_files) != 1 else ''}; {len(ci_hits)} CI workflow{'s' if len(ci_hits) != 1 else ''} with a test command",
        value=len(test_files), available=True,
        explanation=("Recognised test indicators were found." if test_files or ci_hits else
                     "No recognised test files or CI test commands were found. This does not prove that no tests exist."),
        evidence=_fmt_ev(test_files, 3) + [f"CI: {p}" for p in ci_hits[:2]],
        method="Path-pattern matching on the file tree (tests/, *_test.*, *.spec.*, …) and a command search in up to 6 GitHub Actions workflows.",
        limitations="No coverage data was available; no coverage percentage is claimed. Other CI systems were not inspected.",
        concern=not test_files and not ci_hits,
    ))

    # Commit concentration
    if isinstance(commits, list) and commits:
        authors = Counter()
        for c in commits:
            a = (c.get("author") or {}).get("login") or (c.get("commit", {}).get("author") or {}).get("name") or "unknown"
            authors[a] += 1
        n = sum(authors.values())
        top_share = authors.most_common(1)[0][1] / n
        findings.append(Finding(
            id="commit-concentration", category="Commit concentration", title="Share of recent commits by the top contributor",
            measurement=f"{round(top_share * 100)}% of the last {n} commits from one contributor", value=round(top_share * 100),
            explanation="Proportion of the sampled recent commits attributed to the most frequent author. This is not a verified bus factor.",
            evidence=[f"{len(authors)} distinct authors in the sample"],
            method="Authors of the most recent commits returned by the GitHub API (up to 100).",
            limitations="Sample covers recent history only. Contributor names are intentionally not displayed.",
            concern=top_share >= 0.85 and n >= 30,
        ))
        n_commits = n
    else:
        n_commits = 0
        findings.append(Finding(
            id="commit-concentration", category="Commit concentration", title="Share of recent commits by the top contributor",
            measurement="unavailable", available=False,
            explanation="Commit history could not be retrieved.", method="GitHub commits API.",
            limitations="Unavailable measurements are not zero.",
        ))

    # Documentation
    doc_files = [p for p in paths if p.lower() in DOC_NAMES or p.lower().startswith("docs/")]
    has_readme = any(p.lower().startswith("readme") for p in paths)
    findings.append(Finding(
        id="documentation", category="Documentation", title="README and documentation files",
        measurement=("README present" if has_readme else "no README found") + f"; {len(doc_files)} doc file{'s' if len(doc_files) != 1 else ''}",
        value=len(doc_files),
        explanation="Presence of recognised documentation files. Presence does not imply quality.",
        evidence=_fmt_ev(doc_files, 4),
        method="Filename matching in the file tree (README*, CONTRIBUTING*, docs/ …).",
        limitations="Documentation content was not evaluated.",
        concern=not has_readme,
    ))

    # Dependencies
    manifests = [p for p in paths if PurePosixPath(p).name.lower() in MANIFESTS and not _is_excluded(p)]
    dep_msg = f"{len(manifests)} manifest{'s' if len(manifests) != 1 else ''}"
    if pkg_deps:
        dep_msg += f"; package.json lists {pkg_deps[0]} dependencies and {pkg_deps[1]} devDependencies"
    findings.append(Finding(
        id="dependencies", category="Dependency indicators", title="Dependency manifests",
        measurement=dep_msg, value=len(manifests),
        explanation="Observable manifest characteristics only. No outdated or vulnerable dependency claims are made.",
        evidence=_fmt_ev(manifests, 5),
        method="Manifest filename detection; dependency counts from the root package.json when present.",
        limitations="No version or advisory lookups were performed.",
    ))

    scope = Scope(
        repository=full, default_branch=branch, ref=ref if ref != branch else None,
        total_files=len(paths), source_files_in_tree=len(src), files_inspected=len(contents),
        bytes_inspected=sum(len(v.encode()) for v in contents.values()), commits_sampled=n_commits,
        tree_truncated=bool(tree.get("truncated")),
        exclusions=["node_modules / vendor / dist / build / generated directories", "lockfiles", "minified and generated files"],
        limitations=[
            f"Bounded snapshot: {len(contents)} of {len(src)} first-party source files were read.",
            "This is not a comprehensive quality or security audit.",
            *(["The GitHub file tree was truncated for this large repository."] if tree.get("truncated") else []),
        ],
    )
    concerns = [f for f in findings if f.concern]
    n_markers_msg = f"{n_markers} TODO/FIXME markers" if n_markers else "no TODO/FIXME markers in the sample"
    yield prog("energy", "done", f"Measurements complete: {len(concerns)} concern{'s' if len(concerns) != 1 else ''} detected.",
               f"{n_markers_msg} · longest sampled file {max_lines:,} lines · {len(test_files)} test files")
    yield {"type": "analysis", "scope": scope, "findings": findings, "threat": threat_for(findings),
           "archetype": choose_archetype(findings)}


def threat_for(findings: list[Finding]) -> Threat:
    by = {f.id: f for f in findings}
    level, factors = 0, []
    markers = by["unfinished-work"].value or 0
    if markers >= 10:
        level += 1 + (markers >= 50) + (markers >= 150)
        factors.append(f"{int(markers)} TODO/FIXME markers in sampled files")
    if by["large-files"].concern:
        level += 1 + ((by["large-files"].value or 0) >= 6)
        factors.append(f"{int(by['large-files'].value or 0)} sampled files over {LARGE_LINES} lines")
    if by["testing"].concern:
        level += 1
        factors.append("no recognised test indicators")
    if by["commit-concentration"].concern:
        level += 1
        factors.append("high commit concentration in the sample")
    if by["documentation"].concern:
        level += 1
        factors.append("no README found")
    level = min(level, 5)
    labels = ["Serene", "Mild", "Restless", "Dangerous", "Fearsome", "Calamitous"]
    return Threat(label=labels[level], level=level, factors=factors or ["No concerns crossed the detection thresholds"])


def choose_archetype(findings: list[Finding]) -> str:
    by = {f.id: f for f in findings}
    concerns = [f for f in findings if f.concern]
    if not concerns:
        return "guardian"
    hydra = (by["large-files"].value or 0) if by["large-files"].concern else 0
    necro = ((by["unfinished-work"].value or 0) / 10 if by["unfinished-work"].concern else 0) + (2 if by["testing"].concern else 0)
    if hydra == 0 and necro == 0:
        return "necromancer" if len(concerns) > 1 else "guardian"
    return "hydra" if hydra >= necro else "necromancer"
