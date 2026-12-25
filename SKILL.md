---
name: xhs-publish
description: 把已完成的图文文章（公众号/网站稿）改排成小红书 3:4 九卡笔记并经创作服务平台网页版发布。用户说「发小红书/同步到小红书/小红书笔记/把这篇发小红书」时调用。含免扩展权限的页内注入上传绕法、发布回读核验与多渠道贴图规格。
---

# 小红书发布（xhs-publish）

把一篇已验收的图文稿（md 真源 + 贴图）改排成小红书笔记并发布。**不重写史实**：只改排与提炼，史实/存疑按语/图序以 md 为准。

## 硬限（平台）
- 标题 ≤20 字；正文 ≤1000 字（甜点 300-600）；图 6-9 张、3:4 竖版 1080×1440；首张封面、末张互动引导。
- 图内文字每张 ≤50 字、字大而粗；话题标签 6-8 个放正文末尾。

## 流程
1. **读源**：md 真源 + 该篇贴图目录；提炼 beats（封面钩子 / 核心信息 / 2-4 个叙事 beat / 金句 / 互动引导）。
2. **出卡**：`scripts/build_cards.py --spec <spec.json> --img <贴图目录> --out <目录>`。spec 格式见 `examples/changde.spec.json`；版式与精修标准见 `references/card_design.md`。逐张 read_image 复核：文字不挡人物头脸、无裁切、手机字号可读。
3. **供卡**：`python scripts/card_server.py --dir <卡目录> --port 8765`（后台 job；带 CORS）。
4. **注入上传**：借已登录 Chrome（bsk）开 `https://creator.xiaohongshu.com/publish/publish`，切「上传图文」tab；`python scripts/make_inject.py --base http://127.0.0.1:8765 --files card0.png,... --out inject.js`；`bsk evaluate --unverified --file inject.js`。返回 files=N 即编辑表单出现。**为什么不用 bsk upload**：它要求扩展开 Allow access to file URLs，该设置页无法自动化；页内 fetch→File→DataTransfer→input.files 免改扩展。
5. **填写**：`bsk fill --ref '<标题textbox>' --value <标题>`；正文 contenteditable 同法（含话题标签）。ref 从 fresh `bsk sync` 取；PowerShell 里 ref 必须加引号 `'@e53'`。
6. **发布**：点「发布」→ /publish/success「发布成功」。
7. **回读**：`https://creator.xiaohongshu.com/new/note-manager` 核对标题+时间+状态（先「审核中」，机审过后公开）。发布后 3 秒自动跳回发布页，control context 会失效→先 fresh sync 再操作，勿 replay 旧 ref。
8. **收尾**：kill 供卡 job；记录笔记标题/时间/状态。

## 多渠道贴图（专业精修标准）
同一母版场景按渠道出三种构图，**不要把横图整幅塞竖卡**（图内字会小到不可读）：
- 网站/公众号：2.35:1（900×383）
- 小红书：3:4（1080×1440）竖版原生构图，人物放大、元素 ≤5、正文级字号 ≥34px
- 头条：16:9（1920×1080）
精修清单与组件用法见 `references/card_design.md`；线条颗粒统一 v13（混子哥 DNA + 铅笔颗粒只叠线条）。

## 节奏与承接
每周 2-3 篇、与公众号错开 1 天；结尾沿用「评论区丢一个地名」低门槛钩子；48h 后看小眼睛/赞/藏/评反哺选题。负面/求资源评论转人工。

## 红线
- 不碰密码/cookie 导出/第三方代发；只借已登录浏览器页内操作。
- 史实零增饰；存疑按语保留；图内史实元素与考据一致。
