#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重新下载 15 张原始美术图（AI 生成的 PNG），并无损转成 assets/*.webp。

仓库里的 assets/ 已经生成好了，平时不需要跑这个脚本。
只有在素材缺失、损坏，或者想恢复原始素材时才用：

    pip install pillow
    python tools/fetch_assets.py

说明：
- 原图 CDN 偶尔 TLS 握手超时，下载带多次重试（每次间隔递增），并发 6 个连接；
- 转为无损 WebP（lossless），不缩小分辨率；角色立绘保留透明通道；
- 失败时会打印 `::error::` 开头的诊断信息（GitHub Actions 里会直接显示成红色注解）。
"""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen
import sys
import time

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# 文件名 -> 原图地址（AI 生成的原图 PNG）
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
    # 麦香小屋的面包价目表（竖版 3:4，交互浮层弹出）
    "menu_bakery":   "https://aka.doubaocdn.com/s/DiG4zw5HxP",
}

# 需要保留透明通道（alpha）的立绘
ALPHA = {"char_player", "char_amai", "char_linglan", "char_zhiye", "char_dingdang"}

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

# 单个文件最多尝试几次、每次超时几秒
TRIES = 8
TIMEOUT = 40


def note_error(msg):
    print("::error::" + msg, flush=True)


def fetch(name, url):
    """下载一张原图，失败自动重试；返回原始字节。"""
    last = None
    for k in range(1, TRIES + 1):
        t0 = time.time()
        try:
            req = Request(url, headers={
                "User-Agent": UA,
                "Accept": "image/png,image/webp,image/*;q=0.8,*/*;q=0.5",
                "Connection": "close",
            })
            with urlopen(req, timeout=TIMEOUT) as resp:
                raw = resp.read()
            if len(raw) < 1024:
                raise ValueError("响应只有 %d 字节，不像一张图片" % len(raw))
            print("  下载 %-14s 第%d次  %.2f MB  %.1fs" % (name, k, len(raw) / 1e6, time.time() - t0), flush=True)
            return raw
        except Exception as e:  # noqa: BLE001
            last = e
            print("  重试 %-14s 第%d/%d次失败：%r" % (name, k, TRIES, e), flush=True)
            if k < TRIES:
                time.sleep(min(1.5 * k, 6))
    raise RuntimeError("%s 下载失败：%r" % (name, last))


def to_webp(name, raw):
    """无损转 WebP（不缩小尺寸）；立绘保留透明通道。"""
    im = Image.open(BytesIO(raw))
    keep_alpha = name in ALPHA
    im = im.convert("RGBA" if keep_alpha else "RGB")
    out = ASSETS / (name + ".webp")
    kw = {"lossless": True, "quality": 100, "method": 6}
    if keep_alpha:
        kw["exact"] = True
    im.save(out, "WEBP", **kw)
    print("  转码 %-14s %4dx%-4d  ->  %-18s %.2f MB" % (name, im.size[0], im.size[1], out.name, out.stat().st_size / 1e6), flush=True)


def main():
    ASSETS.mkdir(exist_ok=True)
    print("开始下载 %d 张原图（每条最多试 %d 次）…" % (len(SOURCES), TRIES), flush=True)
    raws = {}
    errors = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {name: pool.submit(fetch, name, url) for name, url in SOURCES.items()}
        for name, fut in futs.items():
            try:
                raws[name] = fut.result()
            except Exception as e:  # noqa: BLE001
                errors[name] = e
                note_error("第 1 轮下载失败 %s：%r" % (name, e))

    # 第一轮个别失败的，再单独补一轮（并发 2，慢慢来）
    if errors:
        print("第一轮有 %d 张失败，开始补下载：%s" % (len(errors), ", ".join(errors)), flush=True)
        with ThreadPoolExecutor(max_workers=2) as pool:
            futs = {name: pool.submit(fetch, name, SOURCES[name]) for name in list(errors)}
            for name, fut in futs.items():
                try:
                    raws[name] = fut.result()
                    errors.pop(name, None)
                except Exception as e:  # noqa: BLE001
                    note_error("补下载仍失败 %s：%r" % (name, e))
    if errors:
        note_error("下载阶段失败，缺失：%s" % (", ".join(errors)))
        sys.exit(1)

    print("下载完成，开始转无损 WebP…", flush=True)
    try:
        for name in SOURCES:
            to_webp(name, raws[name])
    except Exception as e:  # noqa: BLE001
        note_error("转码阶段失败：%r" % (e,))
        sys.exit(1)

    total = sum(p.stat().st_size for p in ASSETS.glob("*.webp"))
    print("全部完成：%d 张，共 %.2f MB" % (len(list(ASSETS.glob("*.webp"))), total / 1e6), flush=True)


if __name__ == "__main__":
    main()
