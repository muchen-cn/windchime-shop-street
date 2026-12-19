# 风铃商店街 · Windchime Shop Street

一个手绘水彩绘本风的俯视角交互小游戏 Demo：在童话小镇的商店街上顺着石板路散步，推开 4 间小店的门，和里面的 NPC 聊天。

- 纯前端单页面：**原生 HTML + CSS + JavaScript**，零依赖、零构建，双击就能玩
- 美术：AI 生成的手绘水彩场景 + 全身角色立绘（透明底），全部**无损 WebP**
- 支持键盘、鼠标和手机触屏

## 怎么玩

| 操作 | 说明 |
| --- | --- |
| `方向键` / `WASD` | 在地图上走动 |
| 点地面 | 小人自己走过去（点到店门口会自动进店） |
| 走到店门口 / 点店名招牌 | 出现「↑ 进入 · 店名」，按 `↑` / `Enter` 或点提示条进屋 |
| 靠近或点击 NPC | 弹出对话框，头像 + 名字 + 逐字打字机台词 |
| 点对话框 / `空格` / `Enter` | 显示下一句；打字过程中按一下先显示整句 |
| `← 出门` 按钮 / `Esc` / 走到屋子最下方 | 回到街上 |

### 四间店与 NPC

| 店铺 | NPC | 身份 |
| --- | --- | --- |
| 麦香小屋 | 阿麦 | 面包师（白厨师帽、亚麻围裙、捧着热面包） |
| 铃兰花房 | 铃兰 | 花艺师（侧马尾 + 小白花发饰、绿围裙、抱铃兰花束） |
| 纸页书屋 | 纸页爷爷 | 旧书店店主（针织帽、圆眼镜、大胡子、捧着旧书） |
| 叮当小铺 | 叮当 | 杂货铺小老板（橘色马甲、小围巾、举着玻璃风铃） |

## 动效一览

- **主角**：站立时轻轻呼吸；走路左右摇摆小碎步，往上走略缩小、往下走略放大；影子跟着起伏，每走两步扬起一小团尘土
- **NPC**：四位待机节奏各不相同（阿麦轻快弹跳、铃兰随风摇摆、纸页爷爷缓慢呼吸、叮当像风铃一样晃）；进屋时蹦一下打招呼；靠近时脚底亮暖光圈 + 鎏金描边；对话时轻轻点头；头顶「···」气泡的三点轮流动
- **环境氛围**：街上和花店飘落花瓣，面包房飘暖光尘，书屋窗边浮金色光尘，杂货铺闪小星闪
- **界面**：门口提示条上下浮动、对话框滑入淡出、进出屋幕布过渡

## 本地运行

直接双击打开 `index.html` 即可（图片在同目录的 `assets/` 文件夹里，用的是相对路径，`file://` 下也能正常加载）。

如果部署到 GitHub Pages（Settings → Pages → Source 选 `Deploy from a branch` → `main` / `(root)`），就可以直接在线玩。

## 改文案、改店名

所有要改的字都集中在 `index.html` 里 `<script>` 开头的 **① 文案表 `COPY`**，一行一句，只改引号里的字，别删引号和行尾逗号：

```js
const COPY = {
  streetTitle: "风铃商店街",
  hint: "顺着石板路，去敲敲店门吧 ✦",
  promptEnter: "进入",
  promptExit: "出门 · 回到风铃商店街",
  placeholderDone: "（Demo 占位台词 · 可在文件顶部「文案表」里改成你自己的）",
  shops: {
    bakery: {
      name: "麦香小屋", npc: "阿麦", role: "面包师",
      lines: [
        "欢迎光临麦香小屋——哎？面生的小朋友，第一次来风铃街吧？",
        // …想加几句就加几行
      ]
    },
    // flower / book / shop 同理
  }
};
```

## 目录结构

```
windchime-shop-street/
├─ index.html                  # 游戏本体（单页面：CSS / HTML / JS 都在里面，按 ①-⑩ / ④.1-4.11 分区）
├─ assets/                     # 14 张美术素材（无损 WebP，角色立绘带透明底）
│  ├─ street.webp              #   街景俯视图（1330×1773）
│  ├─ bakery / flower / book / shop .webp   # 四间屋内景（1773×1330）
│  ├─ npc_amai / npc_linglan / npc_zhiye / npc_dingdang .webp   # NPC 圆形头像
│  └─ char_player / char_amai / char_linglan / char_zhiye / char_dingdang .webp  # 全身立绘
├─ tools/
│  ├─ build_singlefile.py      # 打包脚本：把 index.html + assets 内嵌成离线单文件 HTML
│  └─ fetch_assets.py          # 重新下载 14 张原图并无损转 WebP（一般用不到）
├─ .github/workflows/prepare-assets.yml   # CI：自动生成 / 更新 assets
├─ .gitignore
└─ README.md
```

### `index.html` 里的分区

| 位置 | 分区 |
| --- | --- |
| CSS | ① 主题变量与基础 ② 舞台 ③ 环境粒子层 ④ 主角与走路尘土 ⑤ 店名招牌 ⑥ NPC ⑦ HUD ⑧ 对话框 ⑨ 场景切换幕布 ⑩ 封面 |
| HTML | 舞台 `#stage`（背景图 / 粒子层 `#amb` / 动态层 `#fx` / 主角 / HUD / 对话框 / 幕布）+ 封面 `#cover` |
| JS | ① 文案表 ② 美术素材路径与立绘比例 ③ 场景几何 ④ 游戏引擎（4.1 状态 → 4.11 启动与调试入口） |

想调整行走范围、门口位置、NPC 站位、粒子效果，看 **③ 场景几何** 的 `SCENES` / `EXIT_ZONE` / `AMBIENT`（坐标就是背景图的像素坐标）；想改动画，看 CSS 里 ③④⑥ 三段的 `@keyframes`。

## 打包成离线单文件

`index.html` + `assets/` 适合放在仓库里维护；出门想发给别人的话，可以打成一个 HTML：

```bash
python tools/build_singlefile.py
# → dist/风铃商店街_Demo.html （约 37.6 MB，14 张图以 base64 内嵌，断网也能玩）
```

只需要 Python 3 标准库，不用装任何依赖。注意：单文件版本里的图片是 base64，直接改文案仍然只改开头「① 文案表」即可；但改代码建议改 `index.html` 再重新打包。

## 调试参数

正常游玩用不到，截图自检时可以直接跳到某个画面：

| 参数 | 作用 |
| --- | --- |
| `?skip=1` | 跳过封面，并关闭全部动画 |
| `?skip=1&anim=1` | 跳过封面但保留动画 |
| `?skip=1&at=bakery` | 直接站到某间店门口（`bakery` / `flower` / `book` / `shop`） |
| `?skip=1&room=bakery` | 直接进屋 |
| `?skip=1&room=bakery&dialog=1&full=1` | 进屋并打开对话、显示完整第一句 |

## 素材说明

- 场景图、NPC 头像与全身立绘均为 AI 生成的原创水彩风插画（提示词中英文混合，无第三方 IP 素材），无第三方水印
- 全部保留原始分辨率并无损转成 WebP；角色立绘保留透明通道
- 原图暂存于 CDN，若日后素材损坏可运行 `python tools/fetch_assets.py` 重下（需要 `pillow`）

## License

代码以 MIT 协议开源，可自由学习、修改与二次创作；美术素材仅用于本项目展示，请勿搬运去训练或商用。