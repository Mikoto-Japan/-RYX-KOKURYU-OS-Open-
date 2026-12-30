"""Build and inspect the public Markdown distribution using the standard library."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
VERSION = "3.2.0-open.2"
DATE = "2026-12-30"
SKILLS = ["ryx-os", "ryx-racing", "ryx-music", "ryx-visual", "ryx-publish",
          "ryx-web", "ryx-work", "ryx-knowledge", "ryx-ai"]
LINK = re.compile(r"\[([^\]\n]+)\]\(([^)\s]+)\)")


def check_public(path: Path, text: str) -> None:
    patterns = {
        "personal machine path": r"[A-Za-z]:[\\/](?:Users|ドキュメント)",
        "private chat link": r"chatgpt[.]com/c/",
        "private notebook payload": r"(?:notebook/USER[.]md|notebook/MEMORY[.]md)",
        "credential-shaped text": r"(?:ghp_|github_pat_|sk-proj-)[A-Za-z0-9_\-]{20,}",
        "private key": r"-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----",
        "email address": r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}",
    }
    for label, pattern in patterns.items():
        if re.search(pattern, text):
            raise ValueError(f"Public export contains {label}: {path.relative_to(ROOT)}")
    if "\ufffd" in text:
        raise ValueError(f"Invalid replacement character: {path}")


def main() -> None:
    paths = [ROOT / "skills" / name / "SKILL.md" for name in SKILLS]
    paths += sorted((ROOT / "skills").glob("*/references/*.md"))
    if set(paths) != set((ROOT / "skills").rglob("*.md")):
        raise ValueError("Missing or unregistered skill/reference")
    anchors = {p.resolve(): ("skill-" + p.parent.name if p.name == "SKILL.md"
                            else "reference-" + p.stem) for p in paths}
    if len(set(anchors.values())) != len(paths):
        raise ValueError("Duplicate reference or skill anchor")
    parts = [f"---\ntitle: RYX-KOKURYU OS Open Edition\nversion: {VERSION}\n"
             f"date: {DATE}\nlicense: MIT\n---\n\n"
             "# RYX-KOKURYU OS — Open Edition\n\n"
             "Pain in. Product out. 完成までが仕事。\n\n"
             "## この公開版について\n\n"
             "本書は公開用の本体・8領域・実践原則・RYX MUSIC 3.5・WORLD TO SONG 2.0をまとめた配布物です。"
             "個人設定や実際の案件記録は含みません。"
             f"公開配布版 {VERSION} はR3.2の運用手順に対応しています。"
             "実行環境・外部認証・成果の保証を含みません。\n\n"
             "利用先の指示と権限を優先し、ryx-osから主領域を選んで適用してください。"
             "スキル原本から自動生成しています。末尾にMITライセンス全文を収録します。\n\n"
             "## 構成\n\n"]
    for p in paths:
        parts.append(f"- [{p.parent.name if p.name == 'SKILL.md' else p.stem}](#{anchors[p.resolve()]})\n")
    parts.append("- [MIT License](#license)\n\n")
    link_count = 0
    for p in paths:
        text = p.read_text(encoding="utf-8")
        check_public(p, text)
        if p.name == "SKILL.md":
            if not text.startswith("---\n"):
                raise ValueError(f"Missing frontmatter: {p}")
            _, metadata, body = text.split("---\n", 2)
            if f"name: {p.parent.name}\n" not in metadata:
                raise ValueError(f"Name/path mismatch: {p}")
            if p.parent.name == "ryx-os" and f'release: "open-source-{DATE}"' not in metadata:
                raise ValueError(f"Release date mismatch: {p}")
            if f'version: "{VERSION}"' not in metadata or "description: " not in metadata:
                raise ValueError(f"Metadata mismatch: {p}")
        else:
            body, metadata = text, None

        def rewrite(match: re.Match[str]) -> str:
            nonlocal link_count
            label, target = match.groups()
            if "://" in target or target.startswith(("#", "mailto:")):
                return match.group(0)
            dest = (p.parent / target.split("#", 1)[0]).resolve()
            if dest not in anchors:
                raise ValueError(f"Unbundled local link: {p}: {target}")
            link_count += 1
            return f"[{label}](#{anchors[dest]})"

        body = LINK.sub(rewrite, body.strip())
        body = re.sub(r"^(#{1,4}) ", lambda m: "##" + m[1] + " ", body, flags=re.M)
        title = p.parent.name if metadata else p.stem
        parts.append(f'<a id="{anchors[p.resolve()]}"></a>\n\n## {title}\n\n')
        if metadata:
            parts.append("```yaml\n" + metadata.strip() + "\n```\n\n")
        parts.append(body + "\n\n")
    parts.append('<a id="license"></a>\n\n## MIT License\n\n'
                 "外部記事・画像・音源・商標権・外部サービス利用権は本配布物に含みません。\n\n"
                 "```text\n" + (ROOT / "LICENSE").read_text(encoding="utf-8").strip() + "\n```\n")
    combined = "".join(parts)
    ids = re.findall(r'<a id="([^"]+)"', combined)
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate anchors")
    for target in re.findall(r"\]\(#([^)]+)\)", combined):
        if target not in ids:
            raise ValueError(f"Broken anchor: {target}")
    for file in ("README.md", "NOTICE.md", "VALIDATION.md"):
        doc = (ROOT / file).read_text(encoding="utf-8")
        if VERSION not in doc or "R3.2" not in doc:
            raise ValueError(f"Release marker missing: {file}")
    (ROOT / "RYX-KOKURYU-OS.md").write_text(combined, encoding="utf-8", newline="\n")
    public = paths + [ROOT / n for n in ["README.md", "LICENSE", "NOTICE.md",
              "CONTRIBUTING.md", ".gitignore", "VALIDATION.md", "scripts/build.py",
              "scripts/listening_map.py", "scripts/probe_audio.py", "tests/test_listening.py",
              "scripts/review_causes.py", "tests/test_review_causes.py", "tests/test_distribution.py",
              "RYX-KOKURYU-OS.md"]]
    for p in public:
        text = p.read_text(encoding="utf-8")
        check_public(p, text)
        if p.suffix != ".md":
            continue
        for _, target in LINK.findall(text):
            if "://" in target or target.startswith(("#", "mailto:")):
                continue
            dest = (p.parent / target.split("#", 1)[0]).resolve()
            if not dest.is_relative_to(ROOT) or not dest.is_file():
                raise ValueError(f"Broken/escaping file link: {p}: {target}")
    payload = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
               for p in sorted(public)}
    manifest = {"name": "RYX-KOKURYU OS Open Edition", "version": VERSION,
                "date": DATE, "license": "MIT", "source_base": "R3.2",
                "entrypoint": "skills/ryx-os/SKILL.md", "skills": SKILLS,
                "external_connections_configured": False, "nexus_sync": False,
                "sha256": payload}
    (ROOT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)
                                        + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"version": VERSION, "skills": len(SKILLS),
                      "references": len(paths) - len(SKILLS), "local_links": link_count,
                      "anchors": len(ids), "payload_files": len(payload) + 1,
                      "public_content_check": "PASS", "links": "PASS"}, indent=2))


if __name__ == "__main__":
    main()
