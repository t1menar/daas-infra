"""AC-INFRA-019. init-demo-repos.sh дает sha из init-shas.txt."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def test_ac_infra_019_init_shas(tmp_path: Path) -> None:
    work = tmp_path / "demo-work"
    subprocess.run(["bash", str(ROOT / "scripts" / "init-demo-repos.sh"), str(work)], check=True)
    expected = (ROOT / "docs" / "specs" / "demo-services" / "init-shas.txt").read_text(
        encoding="utf-8"
    )
    actual = (work / "init-shas.txt").read_text(encoding="utf-8")
    assert actual == expected
    checkout = work / "a-checkout"
    log = subprocess.check_output(
        ["git", "-C", str(checkout), "log", "-1", "--format=%an %ae %s"],
        text=True,
    )
    assert log.strip() == "daas-demo demo@daas.local init"
    assert (checkout / ".git").is_dir()
    assert not (ROOT / "demo-services" / "a-checkout" / ".git").exists()
