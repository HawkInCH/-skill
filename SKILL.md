---
name: fanqie-auto-publish
description: 番茄小说全自动发文机器人的安装和使用方法。提供 Playwright 自动化脚本，扫码登录后一键批量发布章节。
version: 1.0.0
---

# 番茄小说全自动发文机器人 🍅🤖

基于 Playwright 的番茄小说网页端自动发文工具。

## 功能

- 自动创建章节、填写标题、粘贴正文
- 智能处理新手引导弹窗、错别字提示、内容检测
- 自动勾选"是否使用AI：否"
- 多书隔离管理（按子目录区分不同小说）
- 发布后自动归档

## 快速开始

### 1. 安装依赖

```bash
pip install playwright pillow
playwright install chromium
```

### 2. 扫码登录（仅需一次）

```bash
cd fanqie_auto_publish
python login.py
```

这会弹出一个浏览器窗口，扫码登录番茄作家后台。登录成功后关闭浏览器，会生成 `state.json`（保存登录态）。

### 3. 准备章节

在 `chapters/` 下按书名建子目录，放入 txt 格式的章节文件：

```
chapters/
  └── 我能正常使用灵异物品/
      ├── 001 第1章_防空洞里的铜钱.txt
      ├── 002 第2章_铜钱的说明书.txt
      └── 003 第3章_供销社的瓷娃娃.txt
```

### 4. 一键发布

```bash
python publish_v2.py
```

脚本会自动找到待发章节，逐章填写并发布。

## 文件说明

| 文件 | 说明 |
|------|------|
| `publish_v2.py` | 主发布脚本（修复版，支持最新的两步发布流程） |
| `publish.py` | 原版发布脚本（交互式，可选择发布数量） |
| `login.py` | 扫码登录脚本 |
| `add_text.py` | 为封面图添加书名文字 |
| `rename.py` | 批量重命名章节文件 |
| `requirements.txt` | Python 依赖 |

## 注意事项

- 登录态 `state.json` 约 1~3 个月有效，过期需重新登录
- 首次使用建议先用 `publish.py`（交互式）熟悉流程
- 服务器无显示器的环境需要在 `publish.py` 中将 `headless=False` 改为 `headless=True`
- 番茄平台 UI 可能更新，如遇问题需微调脚本中的选择器
