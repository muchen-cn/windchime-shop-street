#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 index.html + assets/*.webp 打成一个能单独发送的离线单文件 HTML。

用法（在项目根目录执行，只需要 Python 3，无需额外依赖）：
    python tools/build_singlefile.py

输出：
    dist/风铃商店街_Demo.html
    15 张素材会以无损 WebP 的 base64 形式内嵌进 HTML，约 40.4 MB，断网也能玩。
"""
from pathlib import Path
import base64
import os

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "index.html"
ASSETS = ROOT / "assets"
OUT = ROOT / "dist" / "风铃商店街_Demo.html"
EXPECT = 15  # 14 张原有素材 + 1 张麦香小屋面包价目表


def main():
    html = SRC.read_text(encoding="utf-8")
    embedded = 0
    for webp in sorted(ASSETS.glob("*.webp")):
        ref = "assets/" + webp.name
        needle = '"' + ref + '"'
        n = html.count(needle)
        if n == 0:
            continue
        assert n == 1, "素材引用次数异常：%s 出现 %d 次" % (ref, n)
        uri = "data:image/webp;base64," + base64.b64encode(webp.read_bytes()).decode("ascii")
        html = html.replace(needle, '"' + uri + '"')
        embedded += 1
    assert embedded == EXPECT, "期望内嵌 %d 张素材，实际 %d 张，请确认 assets/ 是否完整" % (EXPECT, embedded)
    assert '"assets/' not in html, "还有没内嵌的 assets/ 引用"

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8", newline="\n")
    size = OUT.stat().st_size
    print("已生成 %s（%.2f MB，内嵌 %d 张素材）" % (OUT.relative_to(ROOT), size / 1e6, embedded))


if __name__ == "__main__":
    main()