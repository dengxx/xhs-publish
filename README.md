# xhs-publish

把已验收的图文文章改排成小红书 3:4 九卡笔记，并经创作服务平台网页版（借已登录 Chrome / bsk）发布。含免扩展权限的页内注入上传绕法、发布回读核验、多渠道贴图精修标准。

首篇实测：舆地通鉴《常德这名字，是一个皇帝梦出来的。》2026-12-25 发布（审核中→公开）。

## 用法
1. 备 spec（见 `examples/changde.spec.json`）与贴图目录。
2. `python scripts/build_cards.py --spec spec.json --img <贴图目录> --out <卡目录>`
3. `python scripts/card_server.py --dir <卡目录> --port 8765`（后台）
4. bsk 开 creator 发布页→切上传图文→`python scripts/make_inject.py ...`→`bsk evaluate --unverified --file inject.js`
5. bsk fill 标题/正文→点发布→笔记管理回读。

详见 `SKILL.md` 与 `references/`。

## 依赖
- Python 3 + Pillow；Edge（headless 截图）；bsk（BrowserSkill CLI）+ 已登录小红书的 Chrome。
- 贴图组件库（rough.js + _components5.js + 手写字体）由宿主项目提供；本 skill 只负责改排/发布。

MIT License.
