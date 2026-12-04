import pytest

from backend import analysis, ergo, github
from backend.models import ErgoOutput, Finding, OracleQuestIn, Scope


def test_parse_repo_accepts_valid_forms():
    assert github.parse_repo("pallets/click") == ("pallets", "click")
    assert github.parse_repo("https://github.com/pallets/click.git") == ("pallets", "click")
    assert github.parse_repo("github.com/pallets/click/tree/main") == ("pallets", "click")


@pytest.mark.parametrize("bad", ["", "evil.com/a/b", "http://169.254.169.254/x", "a/b/c", "../x", "a/.."])
def test_parse_repo_rejects_invalid(bad):
    with pytest.raises(github.RepoError):
        github.parse_repo(bad)


def _finding(fid, concern):
    return Finding(id=fid, category=fid, title=fid, measurement="m", value=1, explanation="e", method="m", limitations="l", concern=concern)


SCOPE = Scope(repository="o/r", default_branch="main", total_files=1, source_files_in_tree=1, files_inspected=1,
              bytes_inspected=1, commits_sampled=1, tree_truncated=False, exclusions=[], limitations=[])


def test_quests_with_unknown_or_unsupported_findings_are_rejected():
    findings = [_finding("large-files", True), _finding("testing", False)]
    q = dict(title="t", flavour="f", objective="o", priority="high", effort="small", steps=["s"], victory="v")
    out = ErgoOutput(monster_name="n", subtitle="s", lore="l", personality="p", oracle_intro="i", oracle_commentary="c", quests=[
        OracleQuestIn(finding_ids=["made-up"], **q),
        OracleQuestIn(finding_ids=["testing"], **q),  # finding exists but is not a concern
        OracleQuestIn(finding_ids=["large-files"], **q),
    ])
    quests = ergo.validate_quests(out, findings, SCOPE)
    assert [x.finding_ids for x in quests] == [["large-files"]]
    assert quests[0].issue_url.startswith("https://github.com/o/r/issues/new?")


def test_healthy_repo_gets_guardian():
    assert analysis.choose_archetype([_finding("a", False)]) == "guardian"
