#!/usr/bin/env python3
"""Validate the single development source, then build or verify install/."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "install"
sys.path.insert(0, str(INSTALL))
from install import NAME, artifact_hash, digest, verify

SOURCE = ROOT / "src" / NAME


def frontmatter(path):
    parts = path.read_text(encoding="utf-8").split("---\n", 2)
    if len(parts) != 3 or parts[0]:
        raise ValueError(f"缺少 frontmatter {path}")
    return yaml.safe_load(parts[1])


def target_design():
    approved = []
    for doc in (ROOT / "design/versions").glob("*.md"):
        data = frontmatter(doc)
        if data["version"] != doc.stem or not re.fullmatch(r"\d+\.\d+\.\d+", doc.stem):
            raise ValueError(f"设计版本不匹配 {doc}")
        if data["status"] == "approved":
            approved.append((tuple(map(int, doc.stem.split("."))), doc))
        elif data["status"] != "draft":
            raise ValueError(f"设计状态无效 {doc}")
    if not approved:
        raise ValueError("没有已确认版本")
    return max(approved)[1]


def validate(root, version):
    entry = root / "SKILL.md"
    meta = frontmatter(entry)
    if root.name != NAME or meta["name"] != NAME or meta["metadata"]["version"] != version:
        raise ValueError("目录名、Skill 名称或版本不一致")
    ui_file = root / "agents/openai.yaml"
    ui = yaml.safe_load(ui_file.read_text(encoding="utf-8"))["interface"]
    if (not ui["display_name"] or not 25 <= len(ui["short_description"]) <= 64
            or f"${NAME}" not in ui["default_prompt"]):
        raise ValueError("界面元数据不匹配")

    refs = set((root / "references").glob("*.md"))
    actual = {p for p in root.rglob("*") if p.is_file()}
    if not refs or actual != {entry, ui_file} | refs or any(p.name.startswith(".") for p in refs):
        raise ValueError("交付文件只允许入口、界面元数据和参考文档")
    linked = set()
    for path in [entry, *refs]:
        for link in re.findall(r"\]\(([^)\n]+)\)", path.read_text(encoding="utf-8")):
            target = (path.parent / link.split("#")[0]).resolve()
            if target not in refs:
                raise ValueError(f"无效的运行时引用 {path.name} → {link}")
            if path == entry:
                linked.add(target)
    if linked != refs:
        raise ValueError("存在未从主入口指向的参考文档")


def publish(meta):
    # Validate the staged tree before replacing any part of the release.
    with tempfile.TemporaryDirectory(dir=INSTALL, prefix=".build-") as temp:
        stage = Path(temp)
        shutil.copytree(SOURCE, stage / NAME)
        manifest = ".release.json"
        (stage / manifest).write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        verify(stage)
        moved, added = [], []
        try:
            for name in (NAME, manifest):
                dest = INSTALL / name
                backup = stage / f"previous-{name}"
                if dest.exists():
                    dest.rename(backup)
                    moved.append((backup, dest))
                (stage / name).rename(dest)
                added.append(dest)
            verify(INSTALL)
        except BaseException:
            for dest in added:
                dest.rename(stage / dest.name)
            for backup, dest in moved:
                backup.rename(dest)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--build", action="store_true")
    action.add_argument("--verify", action="store_true")
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    parser.add_argument("--validator", type=Path,
                        default=home / "skills/.system/skill-creator/scripts/quick_validate.py")
    args = parser.parse_args()
    design = target_design()
    meta = dict(version=design.stem, design_document=design.relative_to(ROOT).as_posix(),
                skill_name=NAME, design_sha256=digest(design), artifact_sha256=artifact_hash(SOURCE))
    for path in (INSTALL / NAME, INSTALL / ".release.json"):
        if path.is_symlink():
            raise ValueError(f"成品不能是符号链接 {path}")
    validate(SOURCE, design.stem)
    subprocess.run([sys.executable, "-B", args.validator, SOURCE], check=True)
    if args.build:
        if (INSTALL / NAME).exists() or (INSTALL / ".release.json").exists():
            verify(INSTALL)
        publish(meta)
    if verify(INSTALL) != meta:
        raise ValueError("成品、版本设计与开发源不一致")
    validate(INSTALL / NAME, design.stem)
    subprocess.run([sys.executable, "-B", args.validator, INSTALL / NAME], check=True)
    print(f"{NAME} {design.stem} 校验通过  {meta['artifact_sha256']}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError, yaml.YAMLError) as exc:
        sys.exit(f"发布检查失败，{exc}")
