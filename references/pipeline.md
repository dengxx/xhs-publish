# 发布管线细节（2026-12-25 首篇实测）

## bsk  quirks
- ref 在 PowerShell 必须引号：`bsk click --ref '@e53'`（裸 @eN 被当 splatting 报 MissingArgument）。
- 侧栏/重复按钮外层常 not visible → 点内层 ref。
- 切「上传图文」后 URL 带 `&from=tab_switch`；上传 input 在 DOM 但 bsk upload 仍败（扩展 file-URL 权限）。
- `bsk fill --ref '@e90' --value '...'`；多行正文用 here-string 传 --value。
- 发布成功页 3 秒跳回 → 旧 control context 失效（error: control context no longer belongs）→ fresh `bsk sync` 再取 ref。

## 注入上传（免扩展权限）
1. `python scripts/card_server.py --dir <卡目录> --port 8765`（ACAO:*，仅 127.0.0.1）。
2. `python scripts/make_inject.py --base http://127.0.0.1:8765 --files card0.png,card1.png,... --out inject.js`。
3. `bsk evaluate --unverified --file inject.js`。脚本在页内 fetch 每张卡→blob→`new File`→`DataTransfer`→找 `input[type=file]`→`.files=dt.files`→dispatch `change`（bubbles）。返回 `files=N`。
4. 编辑表单出现后 kill 服务 job。

## 核验
- 笔记管理页回读：标题、发布时间、状态「审核中」→ 公开。
- 若需公开链接：笔记管理点该笔记→复制分享链接；审核中时链接不可公开访问。

## 失败与回退
- evaluate 返回 files=0：检查服务是否在跑、CORS 头、input 选择器（页面改版时重新 sync 找 input）。
- 上传后表单未出现：dispatch 的 change 需 bubbles:true；或页面用 drop 区→改对 drop 元素 dispatch drop 事件（DataTransfer 同）。
