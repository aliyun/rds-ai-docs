---
title: 沙箱
---

# 沙箱代码执行与文件传输

本页介绍如何用 `rds-atk sandbox` 运行代码、传输文件和检查沙箱连接。首次使用时，先[启用沙箱并取得模板 ID](../../agent-runtime/01-sandboxes-and-edge-functions.md)；如需使用自己的容器镜像，参见[创建自定义沙箱模板](../../agent-runtime/05-custom-sandbox-template.md)。

## 前置

安装 `[e2b]` 可选依赖，配置 `E2B_DOMAIN` 和 `E2B_API_KEY`；如需指定已有沙箱，可设置 `RDS_AI_SANDBOX_ID`。见[安装与升级](02-installation.md)与[凭证与身份](03-credentials.md)。

## 数据面（沙箱执行）

```bash
rds-atk sandbox create|kill ...
rds-atk sandbox run-code|exec ...                # 执行代码与命令
rds-atk sandbox upload|download ...              # 文件上传下载
rds-atk sandbox host ...                         # 端口访问
rds-atk sandbox doctor                           # 诊断
```

## 安全披露

!!! danger "高权限聚合须披露确认"

    `ServiceKey` 回退与 `/pg/query` 的 **RLS 绕过**权限会聚合，使用前须披露并确认。service key 不放入沙箱、浏览器或委托子代理。

!!! warning "生成包与隔离"

    生成包下载不等于可以执行；先审阅并建立**真实隔离**，临时目录不等于沙箱。执行生成代码前拒绝绝对/遍历/symlink 条目，按不可信代码审阅指令、脚本与依赖。

## 相关页面

- [Agent](13-agent.md)
- [凭证与身份](03-credentials.md)
- [CLI 通用约定](06-cli-conventions.md)
- [Agent Runtime](../../agent-runtime/index.md)
