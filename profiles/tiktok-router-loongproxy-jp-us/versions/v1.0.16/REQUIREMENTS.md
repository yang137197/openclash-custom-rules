# tiktok-router-loongproxy-jp-us v1.0.16 开发需求

2026-12-17 · candidate · 本地验证通过，用户于 2026-12-18 确认验收，待核对本版调试日志。正式基线为 [v1.0.13](../v1.0.13/REQUIREMENTS.md)，沿用 [v1.0.15](../v1.0.15/REQUIREMENTS.md) 的媒体手选策略。本版单独提供配对的云覆写和本地模板，仅推送至独立测试分支 `codex/flybit-pair-v1016`，不改变正式滚动入口。

## 用户需求及验收条件

- P1 两份模块统一通过 `dual-flybit` 引用唯一的媒体订阅。移除旧机场键名、订阅占位符、固定缓存路径、节点筛选、前缀和云端兼容补丁。本地仅保留 `dual-ikuuu`、`dual-flybit` 两个提供商及一个固定的 `TikTok-ISP-Local`。填好配对模板后，后续换媒体订阅只改 `dual-flybit.url`。
- P2 `Flybit-流媒体` 仅从 `dual-flybit` 按原顺序列出内核可加载的全部节点，前缀为 `Flybit: `。不按国家、名称、协议或编号筛选。不合并 iKuuu、ISP 或其他来源。首项 `REJECT` 用于阻断流量。
- P3 使用原生 `select`。没有有效手选时拒绝流量，节点故障或恢复不自动切换，已选名称从成功更新的列表移除时回到 REJECT。自动检测每 60 秒一次，超时 5000 毫秒，期望 HTTP 204，`lazy: false`。保留 `store-selected: true`，同名选择可能恢复。
- P4 保持 v1.0.15 的分流表、TikTok 链路、其他业务组、DNS 和插件设置。仅此次配对本地模板可复用 v1.0.13 已批准的 `[Overwrite]` 操作，按文件路径和命令全文校验。云模块只含 `[YAML]`。不增加命令、控制器或服务，不写插件 UCI。直连唯一可编辑源为 `rules/manual-direct.yaml`，保留任意合法增删、重复项、格式和同序校验。
- P5 用官方合并程序、真实内核和回环订阅检查配对、订阅隔离、旧缓存、手选故障、删除、空订阅及业务回归。发布前另需本版目标设备脱敏日志、模块顺序和用户验收，核对真实 Flybit 列表、测速、播放、下载和原有业务。未经授权和验收不改变正式版。

## 业务顺序

私网和局域网直连 → .cn 直连 → TikTok 专用美国 ISP 及紧邻 REJECT → 俄罗斯 → 指定流媒体与下载 → Google 默认代理 → Manual-Direct → CN 域名和 IP 直连 → ikuuu-默认代理。俄罗斯和媒体分类仍排除手动直连、CN 域名和已解析的 CN IP。GitHub 普通网页和 API 走默认代理，原指定下载域名走 Flybit。

TikTok首跳和 ikuuu-默认代理继续按 iKuuu 日本 Z 数字 IEPL 顺序回退。俄罗斯组只用 iKuuu 俄罗斯节点。Tiktok美国出口测速保留原美国 SOCKS5 节点的 `udp: false` 及 `dialer-proxy: TikTok首跳`。五个业务组及两个提供商保留检测，GLOBAL 手选且不定时检测。

## 边界

媒体订阅只提供节点，不导入它的规则、代理组和 DNS。机场归属取决于实际 URL，显示前缀无法核实来源。旧固定缓存文件不再被本版引用，模块不删除磁盘文件。同一 URL 刷新失败可能继续使用缓存。重用同名节点时可能沿用先前选择，若需要持续阻断请手选 REJECT。健康检测不证明吞吐量、流媒体解锁或实际播放。

[配对与回退](SETUP.md) · [环境](ENVIRONMENT.json) · [验证结果](VALIDATION.md)
