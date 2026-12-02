#!/usr/bin/env python3
"""清洗巴菲特致股东信英文原文：HTML(md) 与 PDF(txt) 统一转成规范 Markdown。"""
import re, os, sys

RAW = os.path.join(os.path.dirname(__file__), "..", "raw", "txt")
OUT = os.path.join(os.path.dirname(__file__), "..", "en")
os.makedirs(OUT, exist_ok=True)

def clean_html_md(text: str) -> str:
    # 脚注引用 ^[(1)](#N_1_)^ -> [1]
    text = re.sub(r"\^\[\((\d+)\)\]\(#N_\d+\)\^", r"[\1]", text)
    # 空脚注锚点定义 []{#N_1_} -> 删除
    text = re.sub(r"\[\]\{#N_\d+\}", "", text)
    # 去掉 pandoc 残留的硬换行反斜杠（行尾 \）
    text = re.sub(r"\\\s*\n", "\n", text)
    # 美元转义 \$ -> $
    text = text.replace("\\$", "$")
    # 去掉 &nbsp; 等
    text = text.replace("\xa0", " ")
    # 压缩 3+ 连续空行为 1 空行
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"

def clean_pdf_txt(text: str) -> str:
    # 去分页符
    text = text.replace("\f", "\n")
    # 压缩多余空格（保留缩进的表格）——先只清理行尾空格
    text = re.sub(r"[ \t]+\n", "\n", text)
    # 压缩 3+ 连续空行
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"

def build(year: int, content: str, kind: str) -> str:
    header = (
        f"# Berkshire Hathaway Shareholder Letter {year}\n\n"
        f"> Year: {year}  |  Source: berkshirehathaway.com (official)  |  Language: English\n\n"
    )
    return header + content

def main():
    # HTML 源（1977-2001）
    for y in range(1977, 2002):
        src = os.path.join(RAW, f"{y}.md")
        if not os.path.exists(src):
            continue
        with open(src, encoding="utf-8") as f:
            text = f.read()
        text = clean_html_md(text)
        with open(os.path.join(OUT, f"{y}.md"), "w", encoding="utf-8") as f:
            f.write(build(y, text, "html"))
    # PDF 源（2002-2024）
    for y in range(2002, 2025):
        src = os.path.join(RAW, f"{y}.txt")
        if not os.path.exists(src):
            continue
        with open(src, encoding="utf-8") as f:
            text = f.read()
        text = clean_pdf_txt(text)
        with open(os.path.join(OUT, f"{y}.md"), "w", encoding="utf-8") as f:
            f.write(build(y, text, "pdf"))
    files = sorted(os.listdir(OUT))
    print(f"清洗完成，共 {len(files)} 个文件：")
    for fn in files:
        p = os.path.join(OUT, fn)
        print(f"  {fn} : {os.path.getsize(p)} 字节")

if __name__ == "__main__":
    main()
