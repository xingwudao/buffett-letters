#!/usr/bin/env python3
"""后处理：清理 en/ 下所有英文信件里的残留 HTML 标签与分页锚点。"""
import re, os

OUT = os.path.join(os.path.dirname(__file__), "..", "en")

def clean(text: str) -> str:
    # 删除空分页锚点
    text = re.sub(r'<a[^>]*id="page-\d+"[^>]*>\s*</a>', "", text)
    # 删除 div / span 标签（含属性）
    text = re.sub(r'</?(div|span)[^>]*>', "", text)
    # 删除其他残留 HTML 标签（保底，但保留 <...> 不会误删正文里的数字比较）
    text = re.sub(r'</?(article|section|main|header|footer|nav|aside|figure|figcaption|br|p|b|i|em|strong|h[1-6])[^>]*>', "", text)
    # 去行尾两空格（markdown 软换行标记）
    text = re.sub(r'[ \t]+\n', "\n", text)
    # 去 &nbsp; 等
    text = text.replace("\xa0", " ")
    text = text.replace("&nbsp;", " ")
    text = text.replace("&amp;", "&")
    text = text.replace("&reg;", "®").replace("&copy;", "©")
    # 压缩 3+ 空行为 1 空行
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"

def main():
    files = sorted(os.listdir(OUT))
    for fn in files:
        if not fn.endswith(".md"):
            continue
        p = os.path.join(OUT, fn)
        with open(p, encoding="utf-8") as f:
            text = f.read()
        new = clean(text)
        if new != text:
            with open(p, "w", encoding="utf-8") as f:
                f.write(new)
            print(f"{fn}: 已清理")
        else:
            print(f"{fn}: 无变化")

if __name__ == "__main__":
    main()
