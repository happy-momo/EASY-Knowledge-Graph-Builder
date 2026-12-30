"""
文档链接与图片校验脚本

扫描 README*.md、CONTRIBUTING.md、CHANGELOG.md 与 docs/**/*.md 中的
相对链接和图片引用，验证目标文件存在；验证被引用图片非空。

用法：
    python scripts/verify_docs.py

有断链时 exit 1。
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
MD_FILES = (
    list(ROOT.glob("README*.md"))
    + [ROOT / "CONTRIBUTING.md", ROOT / "CHANGELOG.md"]
    + sorted((ROOT / "docs").rglob("*.md"))
)

# 匹配 markdown 链接与图片：[text](target) / ![alt](target)
LINK_RE = re.compile(r'!?\[[^\]]*\]\(([^)]+)\)')
# 代码块围栏，避免校验代码块里的假链接
FENCE_RE = re.compile(r'^\s*```')

def strip_code_blocks(text: str) -> str:
    lines, in_fence, out = text.splitlines(), False, []
    for line in lines:
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def main() -> int:
    broken = []
    checked = 0

    for md in MD_FILES:
        if not md.exists():
            broken.append(f"文件缺失: {md.relative_to(ROOT)}")
            continue
        text = strip_code_blocks(md.read_text(encoding="utf-8"))
        for m in LINK_RE.finditer(text):
            target = m.group(1).strip()
            # 跳过外链、锚点、邮件
            if (target.startswith(("http://", "https://", "mailto:", "#"))
                    or target == ""):
                continue
            # 去掉锚点后缀与 issue/pr 模板（相对路径）
            path_part = target.split("#")[0]
            if not path_part:
                continue
            checked += 1
            resolved = (md.parent / path_part).resolve()
            if not resolved.exists():
                broken.append(
                    f"{md.relative_to(ROOT)}: 断链 -> {target}"
                )
            elif resolved.suffix.lower() == ".png" and resolved.stat().st_size < 1024:
                broken.append(
                    f"{md.relative_to(ROOT)}: 图片过小(可能空白) -> {target}"
                )

    print(f"校验 {len(MD_FILES)} 个 markdown 文件, {checked} 个相对链接")
    if broken:
        print(f"\n发现 {len(broken)} 个问题:")
        for b in broken:
            print(f"  ✗ {b}")
        return 1
    print("全部链接与图片有效 ✓")
    return 0


if __name__ == "__main__":
    sys.exit(main())
