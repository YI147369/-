# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

个人在线简历制作工具 — 左侧表单编辑，右侧 A4 实时预览，支持 AI 辅助写作和中英文双语简历。

## 运行与开发

```bash
# 启动开发服务器
python server.py
# 运行在 http://localhost:8765

# 语法检查
python -m py_compile server.py
python -m py_compile db.py
```

没有构建工具、测试框架或 package manager。项目是纯 Python + 单文件 HTML。

## 架构

- **`server.py`** — 单文件 HTTP 服务端，基于 `http.server.BaseHTTPRequestHandler`。端口 8765。
  - `GET /` 和静态文件：返回 `index.html` 或请求路径所对应的文件
  - `POST /`：AI 对话代理，将请求转发到 DeepSeek（默认）或 Anthropic API，通过 `x-api-key` 头传递用户密钥
  - `POST /api/auth/login` / `/api/auth/register`：注册登录，新用户赠送 2 积分
  - `GET /api/user/info?username=`：查询用户信息
  - `GET /api/plans`：返回充值套餐列表
  - `POST /api/credits/recharge`：沙箱积分充值（无需支付模块）
  - `POST /api/credits/deduct`：扣减积分
  - `GET /api/credits?username=`：查询积分余额
  - `POST /api/order/create`：创建支付订单（需要 `payments` 模块）
  - `POST /api/callback/wechat` / `/api/callback/alipay`：支付回调（需要 `payments` 模块）
  - `/api/callback/wechat/mock` / `/api/callback/alipay/mock`：沙箱模拟支付成功
  - 路由匹配基于 `self.path` 字符串前缀，顺序敏感
  - `_send_json`、`_read_body`、`_handle_api` 为内部辅助方法
  - 可选导入 `payments` 模块，不存在时支付端点返回 503，沙箱充值不受影响

- **`db.py`** — 文件级 JSON 数据库。数据存储在 `data/db.json`。
  - `{"users": {username: {password_hash, credits, created_at}}, "orders": {order_id: {status, ...}}}`
  - 密码用 SHA256 哈希
  - `init_db()` 在 server 启动时调用，确保存在 `local/local` 本地用户
  - `add_credits()` 对不存在的用户会自动创建（空密码）
  - `update_order_status()` 返回 `is_first` 标记防止重复到账

- **`index.html`** — 完整前端，约 70KB+ 单文件。所有 CSS/JS 内联，无外部依赖。
  - 左侧 `edit-panel`：表单区域，按 section 分组，支持折叠展开
  - 右侧 `preview-card`：A4 尺寸实时预览 (210mm × 297mm)
  - `renderZh()` / `renderEn()`：中英文简历渲染函数，直接操作 DOM 拼接 HTML
  - AI 写作功能：调用 `/` 代理端点，消耗积分（每次 2 积分）
  - 积分系统：顶部显示余额，充值弹窗支持沙箱模式
  - 打印样式：`@media print` 隐藏编辑面板，只显示简历预览

- **`payments`**（可选模块）— 微信/支付宝真实支付集成。未安装时系统自动降级为沙箱模式，充值积分直接到账。

- **`data/db.json`** — 运行时数据库文件。不要手动编辑。

## 常见注意事项

- 前端所有逻辑在 `index.html` 的单个 `<script>` 标签内，约 1000+ 行，修改时需注意函数作用域和全局状态
- 后端路由通过 `self.path.startswith()` 匹配，`/api/credits` 有三个变体（余额查询、扣除、充值），注意 `if` 分支顺序
- `local` 用户是预置本地账号（用户名 `local`，密码 `local`），不可删除
- 没有 HTTPS — 仅用于本地开发
