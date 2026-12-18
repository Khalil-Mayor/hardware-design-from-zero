#!/usr/bin/env python3
"""把《硬件设计从零到一》的章节拼成单文件（Markdown + HTML，可选 PDF）。

用法：
    python build_book.py            # 生成 合集全文.md / 合集全文.html
    python build_book.py --pdf      # 另外用 Edge 打印 合集全文.pdf

以后加章节：把 .md 放进对应目录，更新 README 的目录，然后重新运行本脚本。
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# 拼接顺序（README 是索引，不放进正文；00 导读放最前面）
ORDER = [
    "00_导读.md",
    "第1篇_硬件的从零到一.md",
    "第1篇_附录_PCB入门路线图与检查清单.md",
    "第2篇_双通道测量仪实战/01_指标与方案.md",
    "第2篇_双通道测量仪实战/02_框图_电源树_引脚.md",
    "第2篇_双通道测量仪实战/03_原理图_电源.md",
    "第2篇_双通道测量仪实战/04_原理图_MCU最小系统.md",
    "第2篇_双通道测量仪实战/05_原理图_电压通道.md",
    "第2篇_双通道测量仪实战/06_原理图_频率通道.md",
    "第2篇_双通道测量仪实战/07_原理图_人机与接口.md",
    "第2篇_双通道测量仪实战/08_网表复核.md",
    "第2篇_双通道测量仪实战/09_封装与BOM.md",
    "第2篇_双通道测量仪实战/10_PCB布局.md",
    "第2篇_双通道测量仪实战/11_PCB布线.md",
    "第2篇_双通道测量仪实战/12_DRC_打样.md",
    "第2篇_双通道测量仪实战/13_焊接上电调试.md",
    "第2篇_双通道测量仪实战/14_固件与标定_待续.md",
    "第3篇_工具书/01_数据手册阅读法.md",
    "第3篇_工具书/02_公式速查.md",
    "第3篇_工具书/03_检查清单.md",
    "第3篇_工具书/04_错题本.md",
    "第3篇_工具书/05_新项目模板.md",
    "第3篇_工具书/06_测试记录模板.md",
]

LINK_RE = re.compile(r"(!?\[[^\]]*\]\()([^)]+)(\))")


def rewrite_links(text: str, src: Path) -> str:
    """把章节里的相对链接改成相对合集根目录的链接。"""
    base = src.parent

    def repl(m: re.Match) -> str:
        prefix, target, suffix = m.group(1), m.group(2), m.group(3)
        if target.startswith(("http://", "https://", "#", "mailto:", "data:")):
            return m.group(0)
        if target.startswith("/"):
            return m.group(0)
        path_part, _, anchor = target.partition("#")
        resolved = (base / path_part).resolve()
        try:
            rel = resolved.relative_to(ROOT).as_posix()
        except ValueError:
            return m.group(0)
        if anchor:
            rel += "#" + anchor
        return prefix + rel + suffix

    return LINK_RE.sub(repl, text)


def build_markdown() -> str:
    parts = [
        "<!-- 本文件由 build_book.py 自动生成；请修改各章节源文件，不要直接改这里。 -->",
        "",
        "# 硬件设计从零到一（第一册·全文）",
        "",
        "> 第一册：从画第一块板，到做出一台双通道测量仪。版本 V1.1，2026-12-18。",
        "> 章节源文件在仓库根目录与第 1–3 篇目录下；本文件由 `build_book.py` 拼接。",
        "",
    ]
    for rel in ORDER:
        path = ROOT / rel
        if not path.exists():
            print(f"[skip] 找不到 {rel}", file=sys.stderr)
            continue
        text = path.read_text(encoding="utf-8").strip()
        text = rewrite_links(text, path)
        parts.append("\n\n---\n\n" + text)
    return "\n".join(parts).rstrip() + "\n"


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>硬件设计从零到一（第一册·全文）</title>
<style>
  :root {{ --fg:#1f2328; --muted:#59636e; --line:#d0d7de; --bg:#ffffff; --code:#f6f8fa; --accent:#0969da; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--fg);
         font-family: -apple-system, "Segoe UI", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
         line-height: 1.75; }}
  .wrap {{ max-width: 980px; margin: 0 auto; padding: 32px 28px 80px; }}
  header {{ border-bottom: 2px solid var(--line); margin-bottom: 28px; padding-bottom: 18px; }}
  header h1 {{ margin: 0 0 6px; font-size: 30px; }}
  header p {{ margin: 4px 0; color: var(--muted); }}
  .toc {{ background: #f6f8fa; border: 1px solid var(--line); border-radius: 8px;
          padding: 12px 18px; margin: 18px 0 32px; }}
  .toc h2 {{ font-size: 16px; margin: 4px 0 8px; border: none; }}
  .toc ul {{ margin: 0; padding-left: 20px; }}
  .toc li {{ margin: 2px 0; }}
  .toc a {{ color: var(--accent); text-decoration: none; }}
  .toc a:hover {{ text-decoration: underline; }}
  h1 {{ font-size: 25px; margin: 44px 0 12px; padding-bottom: 8px; border-bottom: 1px solid var(--line); }}
  h2 {{ font-size: 20px; margin: 30px 0 10px; }}
  h3 {{ font-size: 17px; margin: 22px 0 8px; }}
  h4 {{ font-size: 15.5px; margin: 18px 0 6px; }}
  p {{ margin: 10px 0; }}
  a {{ color: var(--accent); }}
  blockquote {{ margin: 12px 0; padding: 8px 16px; border-left: 4px solid var(--accent);
                background: #f0f6fc; color: #24323d; }}
  code {{ font-family: Consolas, "Cascadia Code", "Courier New", monospace; font-size: 0.92em;
          background: var(--code); padding: 2px 5px; border-radius: 4px; }}
  pre {{ background: var(--code); border: 1px solid var(--line); border-radius: 8px;
         padding: 12px 14px; overflow-x: auto; line-height: 1.5; }}
  pre code {{ background: none; padding: 0; font-size: 0.9em; }}
  table {{ border-collapse: collapse; width: 100%; margin: 14px 0; font-size: 0.95em; }}
  th, td {{ border: 1px solid var(--line); padding: 6px 9px; vertical-align: top; }}
  th {{ background: #f6f8fa; text-align: left; }}
  tr:nth-child(even) td {{ background: #fbfcfd; }}
  img {{ max-width: 100%; height: auto; border: 1px solid var(--line); border-radius: 6px; }}
  hr {{ border: none; border-top: 1px solid var(--line); margin: 34px 0; }}
  li {{ margin: 4px 0; }}
  footer {{ margin-top: 50px; padding-top: 16px; border-top: 1px solid var(--line); color: var(--muted); font-size: 13px; }}
  @media print {{
    .wrap {{ max-width: none; padding: 0; }}
    a {{ color: inherit; text-decoration: none; }}
    h1 {{ page-break-before: always; }}
    h1:first-of-type {{ page-break-before: auto; }}
    pre, table, img, blockquote {{ page-break-inside: avoid; }}
    .toc {{ page-break-after: always; }}
  }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>硬件设计从零到一</h1>
  <p>第一册：从画第一块板，到做出一台双通道测量仪</p>
  <p>版本 V1.1 · 2026-12-18 · 第 1 篇（基本功）+ 第 2 篇（项目实战）+ 第 3 篇（工具书）</p>
</header>
<div class="toc">
<h2>目录</h2>
{toc}
</div>
{body}
<footer>
  由 build_book.py 自动生成。源文件：各章节 Markdown；图片/网表/BOM 在 assets/。
</footer>
</div>
</body>
</html>
"""


def build_html(md_text: str) -> str:
    import markdown

    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        extension_configs={"toc": {"toc_depth": "1-1", "title": ""}},
    )
    body = md.convert(md_text)
    toc = md.toc
    # 去掉目录里的“硬件设计从零到一（第一册·全文）”这一条（它是书名，不是章节）
    toc = re.sub(r"<li>.*?</li>\s*", "", toc, count=1, flags=re.S)
    return HTML_TEMPLATE.format(toc=toc, body=body)


def main() -> int:
    md_text = build_markdown()
    md_path = ROOT / "合集全文.md"
    html_path = ROOT / "合集全文.html"
    md_path.write_text(md_text, encoding="utf-8")
    html = build_html(md_text)
    html_path.write_text(html, encoding="utf-8")
    print(f"生成 {md_path.name}，{len(md_text)} 字符")
    print(f"生成 {html_path.name}，{len(html)} 字符")

    if "--pdf" in sys.argv:
        edge_candidates = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        ]
        edge = next((Path(p) for p in edge_candidates if Path(p).exists()), None)
        if not edge:
            print("找不到 Edge，跳过 PDF", file=sys.stderr)
            return 0
        pdf_path = ROOT / "合集全文.pdf"
        url = html_path.as_uri()
        cmd = [
            str(edge),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            url,
        ]
        print("正在用 Edge 打印 PDF……")
        try:
            subprocess.run(cmd, check=True, timeout=180)
            print(f"生成 {pdf_path.name}")
        except Exception as e:
            print(f"PDF 生成失败：{e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
