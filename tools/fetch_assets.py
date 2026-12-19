#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重新下载 14 张原始美术图（AI 生成的 PNG），并无损转成 assets/*.webp。

仓库里的 assets/ 已经生成好了，平时不需要跑这个脚本。
只有在素材缺失、损坏或者想恢复原始素材时才用：

    pip install pillow
    python tools/fetch_assets.py

说明：转为无损 WebP（lossless），不缩小分辨率；角色立绘保留透明通道。
"""
from pathlib import Path
from urllib.request import Request, urlopen
from io import BytesIO

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# 文件名 -> 原图地址（AI 生成的无字原图 PNG）
SOURCES = {
    # 场景：街景（3:4 竖版）+ 四间屋内景（4:3 横版）
    "street":        "https://aka.doubaocdn.com/s/461hEyYwuz",
    "bakery":        "https://aka.doubaocdn.com/s/SEco4Beknx",
    "flower":        "https://aka.doubaocdn.com/s/c4B9Euog3q",
    "book":          "https://aka.doubaocdn.com/s/mjsGRY3C3p",
    "shop":          "https://aka.doubaocdn.com/s/R4xUY8qnED",
    # NPC 圆形头像（对话框用）
    "npc_amai":      "https://aka.doubaocdn.com/s/w30FGxmUyP",
    "npc_linglan":   "https://aka.doubaocdn.com/s/Ckd6NWWWOl",
    "npc_zhiye":     "https://aka.doubaocdn.com/s/HXbjXkedxg",
    "npc_dingdang":  "https://aka.doubaocdn.com/s/f9OhPEJDtc",
    # 全身立绘（透明底）：主角 + 四位 NPC
    "char_player":   "https://aka.doubaocdn.com/s/iFZoAC6qzK",
    "char_amai":     "https://aka.doubaocdn.com/s/MapYlu1MpO",
    "char_linglan":  "https://aka.doubaocdn.com/s/z2o2tU2V31",
    "char_zhiye":    "https://aka.doubaocdn.com/s/4mu2P7eKcm",
    "char_dingdang": "https://aka.doubaocdn.com/s/ufX1WqaK2V",
}

# 需要保留透明通道（alpha）的立绘
ALPHA = {"char_player", "char_amai", "char_linglan", "char_zhiye", "char_dingdang"}


def main():
    ASSETS.mkdir(exist_ok=True)
    for name, url in SOURCES.items():
        req = Request(url, headers={"User-Agent": "Mozilla/5.0 windchime-shop-street"})
        raw = urlopen(req, timeout=120).read()
        im = Image.open(BytesIO(raw))
        keep_alpha = name in ALPHA
        im = im.convert("RGBA" if keep_alpha else "RGB")
        out = ASSETS / (name + ".webp")
        if keep_alpha:
            im.save(out, "WEBP", lossless=True, quality=100, method=6, exact=True)
        else:
            im.save(out, "WEBP", lossless=True, quality=100, method=6)
        print("%-14s %4dx%-4d  ->  %-18s %.2f MB" % (name, im.size[0], im.size[1], out.name, out.stat().st_size / 1e6))


if __name__ == "__main__":
    main()