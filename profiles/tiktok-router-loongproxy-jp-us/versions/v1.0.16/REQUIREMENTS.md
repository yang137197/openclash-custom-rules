# tiktok-router-loongproxy-jp-us v1.0.16 开发需求

2026-12-18 · stable · 用户验收通过，已核对[环境记录](ENVIRONMENT.json)。基于 [v1.0.13](../v1.0.13/REQUIREMENTS.md) 和 [v1.0.15 手选方案](../v1.0.15/REQUIREMENTS.md)，使用独立的 Flybit 提供商。正式版同步到原滚动地址。

## 用户需求及验收条件

- P1 两份模块统一通过 `dual-flybit` 引用唯一的媒体订阅。移除旧机场键名、订阅占位符、固定缓存路径、节点筛选、前缀和云端兼容补丁。本地仅保留 `dual-ikuuu`、`dual-flybit` 两个提供商及一个固定的 `TikTok-ISP-Local`。填好配对模板后，后续换媒体订阅只改 `dual-flybit.url`。
- P2 `Flybit-流媒体` 仅从 `dual-flybit` 按原顺序列出内核可加载的全部节点，前缀为 `Flybit: `。不按国家、名称、协议或编号筛选。不合并 iKuuu、ISP 或其他来源。首项 `REJECT` 用于阻断流量。
- P3 使用原生 `select`。没有有效手选时拒绝流量，节点故障或恢复不自动切换，已选名称从成功更新的列表移除时回到 REJECT。自动检测每 60 秒一次，超时 5000 毫秒，期望 HTTP 204，`lazy: false`。保留 `store-selected: true`，同名选择可能恢复。
- P4 保持 v1.0.15 的分流表、TikTok 链路、其他业务组、DNS 和插件设置。仅本次新增的配对本地模板获准复用 v1.0.13 已批准的 `[Overwrite]` 操作，按文件路径和命令全文校验。云模块只含 `[YAML]`。不增加命令、控制器或服务，不写插件 UCI。直连唯一可编辑源为 `rules/manual-direct.yaml`，保留任意合法增删、重复项、格式和同序校验。
- P5 用官方合并程序、真实内核和回环订阅检查配对、订阅隔离、旧缓存、手选故障、删除、空订阅及业务回归。正式发布须核对设备日志、模块顺序和用户验收。各项证据及限制见[验证记录](VALIDATION.md)。

## 业务顺序

私网和局域网直连 → .cn 直连 → TikTok 专用美国 ISP 及紧邻 REJECT → 俄罗斯 → 指定流媒体与下载 → Google 默认代理 → Manual-Direct → CN 域名和 IP 直连 → ikuuu-默认代理。俄罗斯和媒体分类仍排除手动直连、CN 域名和已解析的 CN IP。GitHub 普通网页和 API 走默认代理，原指定下载域名走 Flybit。

TikTok首跳和 ikuuu-默认代理继续按 iKuuu 日本 Z 数字 IEPL 顺序回退。俄罗斯组只用 iKuuu 俄罗斯节点。Tiktok美国出口测速保留原美国 SOCKS5 节点的 `udp: false` 及 `dialer-proxy: TikTok首跳`。五个业务组及两个提供商保留检测，GLOBAL 手选且不定时检测。

### 指定流媒体与下载范围

规则涵盖 YouTube、Netflix、Telegram（域名和已解析 IP）、Disney+、HBO、Prime Video、Twitch、Spotify、Apple TV+、Steam、Epic Games、Blizzard、MEGA、Dropbox，以及 `release-assets.githubusercontent.com` 和 `objects.githubusercontent.com`。依据域名、规则集或地址匹配，不按文件大小识别。规则集范围可能包括同一平台的普通页面。

## 边界

P3 描述 Mihomo 原生手选组的行为。OpenClash 的「自动选择解锁节点」可以通过控制接口改写选择。要保留手选结果，建议按[设置说明](SETUP.md#openclash-设置建议)关闭该功能。模块不强制修改插件开关。

媒体订阅只提供节点，不导入它的规则、代理组和 DNS。机场归属取决于实际 URL，显示前缀无法核实来源。旧固定缓存文件不再被本版引用，模块不删除磁盘文件。同一 URL 刷新失败可能继续使用缓存。重用同名节点时可能沿用先前选择，若需要持续阻断请手选 REJECT。健康检测不证明吞吐量、流媒体解锁或实际播放。

[配对与回退](SETUP.md) · [环境](ENVIRONMENT.json) · [验证结果](VALIDATION.md)
