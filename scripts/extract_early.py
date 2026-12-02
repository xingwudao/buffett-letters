#!/usr/bin/env python3
"""从 berkshireletters.com 抓取的页面中提取 1965-1976 信件正文，转成 Markdown。"""
import re, os, subprocess

RAW = os.path.join(os.path.dirname(__file__), "..", "raw")
OUT = os.path.join(os.path.dirname(__file__), "..", "en")
TMP = os.path.join(RAW, "_prose_tmp")
os.makedirs(TMP, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

years = list(range(1965, 1977))

def extract_prose(html: str) -> str:
    m = re.search(r'<article[^>]*class="[^"]*prose[^"]*"[^>]*>(.*?)</article>', html, re.S)
    if not m:
        m = re.search(r'<article[^>]*>(.*?)</article>', html, re.S)
    return m.group(1) if m else ""

for y in years:
    src = os.path.join(RAW, f"early_{y}.html")
    with open(src, encoding="utf-8") as f:
        html = f.read()
    prose = extract_prose(html)
    if not prose:
        print(f"{y}: 未提取到正文！")
        continue
    tmp_html = os.path.join(TMP, f"{y}.html")
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(prose)
    md = subprocess.run(
        ["pandoc", "-f", "html", "-t", "gfm", "--wrap=none", tmp_html],
        capture_output=True, text=True
    ).stdout
    # 清洗
    md = re.sub(r"\\\s*\n", "\n", md)
    md = md.replace("\\$", "$")
    md = re.sub(r"\n{3,}", "\n\n", md)
    header = (
        f"# Berkshire Hathaway Shareholder Letter {y}\n\n"
        f"> Year: {y}  |  Source: berkshireletters.com (Berkshire early letters)  |  Language: English\n\n"
    )
    out = os.path.join(OUT, f"{y}.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(header + md.strip() + "\n")
    print(f"{y}: {os.path.getsize(out)} 字节")

print("完成。")
