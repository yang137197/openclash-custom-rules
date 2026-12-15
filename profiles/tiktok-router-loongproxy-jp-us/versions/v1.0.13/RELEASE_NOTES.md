# tiktok-router-loongproxy-jp-us v1.0.13

**stable · 2026-12-15**　用户已确认实机测试通过并授权发布。[需求 A1–A6](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/REQUIREMENTS.md) · [部署、设置与回退](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/SETUP.md) · [环境记录](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/ENVIRONMENT.json) · [验证记录](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/VALIDATION.md)

## 本版变化

- 配对本地模块在完整配置合并时，通过一条经校验的官方 `[Overwrite]` 操作，从 iKuuu 原始 YAML 继承与节点入口匹配的 `+.` 后缀 TCP DNS，写入 `dns.proxy-server-nameserver-policy`。排除固定 ISP。无合格映射时使用通用节点 DNS。完整云模块仅含 `[YAML]`。
- 相较上一正式版 v1.0.9，新增俄罗斯分流和 .cn 直连。保留 v1.0.12 的五组、分流顺序和 TikTok 链路。无需安装控制器或服务，不改插件开关。
- 完整订阅建议每天 04:00 更新，内容变更并重新合并后才会刷新节点 DNS。提供商每小时刷新，不会重算 DNS。俄罗斯规则集每 86400 秒更新。无法保证已解析 IP 的连接质量。

## 完整云覆写

**v1.0.13 标签固定订阅**（锁定本版快照）

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/openclash-overwrite.conf

SHA-256 `039ce92c9269818c04a3bac669fd2e5bcf14cf39745f9255573e11c89bdb5ff7`

**日常滚动订阅**（随正式版及手动直连更新）

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf

两者选择其一。云模块与本地模板和验收候选 [0cbc423](https://github.com/yang137197/openclash-custom-rules/commit/0cbc423ee9f81021a6972aae4970f4d07427bae2) 对应文件逐字节相同，云模块首行保留 `candidate` 注释。固定标签和校验值用于确认本次发布。后续日常直连更新会改变滚动文件的哈希。

## 配对本地模块

[下载 local-tiktok-proxy.conf](https://github.com/yang137197/openclash-custom-rules/releases/download/tiktok-router-loongproxy-jp-us-v1.0.13/local-tiktok-proxy.conf) 是唯一的本地占位模板附件。

SHA-256 `7f7a52ea93681105f911bb465ca35b98c4534efb0f60aaf4a427cab1212e370b`

以下示例全部虚构。只在路由器本地替换占位值，字符串按 YAML 规则加引号，端口为无引号整数。不得上传、提交或公开填写后的文件。

| 占位字段 | 服务商提供的值 | 虚构示例 |
|---|---|---|
| `FILL_ME_IKUUU_SUBSCRIPTION_URL` | iKuuu 完整 Mihomo YAML 订阅 URL | `"https://ikuuu.example.invalid/config.yaml"` |
| `FILL_ME_LIANGXINYUN_SUBSCRIPTION_URL` | 良心云 Mihomo YAML 订阅 URL | `"https://lxy.example.invalid/config.yaml"` |
| `FILL_ME_PROXY_HOST` | Loongproxy 美国 SOCKS5 主机，不含协议及端口 | `"us.example.invalid"` |
| `FILL_ME_PROXY_PORT` | Loongproxy 端口，取值 1–65535 | `1080` |
| `FILL_ME_USERNAME` | Loongproxy 用户名 | `"example-user"` |
| `FILL_ME_PASSWORD` | Loongproxy 密码 | `"example-only"` |

保留 `dual-ikuuu`、`dual-liangxinyun`、过滤条件、`TikTok-ISP-Local`、`type: socks5`、`udp: false`、`dialer-proxy: TikTok首跳` 和整段 DNS 继承命令。主配置必须是带顶层 `proxies` 和 `dns.nameserver-policy` 的 iKuuu 完整订阅。

1. 备份两份原模块、URL、启用状态、匹配路径、顺序和更新预约。用过本版测试配对的用户保留已填写的本地模块，云地址切回滚动入口即可。旧版用户须按设置说明同步升级本地模块。
2. 内置模块置顶，完整云覆写在配对本地模块上方。仅启用云和本地这两项，匹配同一主配置。更新后统一重启 OpenClash，已有连接可能中断。核对运行配置中的节点 DNS、五组和业务。
3. 异常时恢复备份的配对模块、顺序、路径及预约，重启后复测。退回上一正式版时用 [v1.0.9 固定覆写](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/openclash-overwrite.conf) 和对应本地模块，避免滚动地址重新引入新版。

## 分流与限制

私网和局域网直连 → 识别到的 .cn 域名直连 → TikTok 专用 ISP 及紧邻 REJECT → 俄罗斯 → 指定流媒体和下载走良心云 → Google 默认代理 → Manual-Direct → CN 域名和已解析 CN IP 直连 → ikuuu-默认代理。俄罗斯和良心云分类排除手动直连、CN 域名和已解析 CN IP。手动规则唯一维护源为 `rules/manual-direct.yaml`。

- TikTok首跳与 ikuuu-默认代理仅用 iKuuu 日本 Z 数字 IEPL。俄罗斯组仅用 iKuuu 俄罗斯节点，覆盖 Ozon、VK 等。各组按过滤后的订阅顺序回退。
- Tiktok美国出口测速仅使用原 Loongproxy 美国 ISP，经 TikTok首跳连接。保留 UDP 拒绝保护，不回退其他出口或直连。
- 良心云-日本专线流媒体按日本专线流媒体 01–99、高速 CUCM 01–99 依次回退，覆盖指定流媒体、Telegram、网盘、游戏平台和专用下载域名。
- 五组和提供商每 60 秒检测，超时 5 秒，期望 HTTP 204，`lazy: false`。GLOBAL 手动且不定时检测。前序节点恢复时会回切，不按最低延迟或近期稳定性排名。

## 验收范围

- 实机日志采集于 2026-12-14 21:56:02。OpenClash 0.48.002、Mihomo alpha-gbc76c13、OpenWrt 24.10.2 r7492-3fda82b52、QEMU x86_64、内核 6.12.38。Fake-IP、规则模式、Dnsmasq 转发、自定义 DNS 和禁用 QUIC 开启，IPv6 代理与 IPv6 DNS 关闭。详细基线见 SETUP.md。
- 运行配置中已看到专用节点 DNS、五组和规则提供商，完整更新计划为每天 04:00。用户补充确认模块顺序及启用范围。实机整体测试通过，未单独取证计划执行、真实 DNS 轮换、TikTok 播放、俄罗斯业务或配对回退。
- 本地 83 项单元测试和 100 项官方合并与 Mihomo 合成测试通过。模拟 DNS 更新、故障回退和流量分流的结果仅用于回归验证。
