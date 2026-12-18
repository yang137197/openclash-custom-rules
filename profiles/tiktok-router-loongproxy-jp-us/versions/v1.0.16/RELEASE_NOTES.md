# tiktok-router-loongproxy-jp-us v1.0.16 — stable

2026-12-18 · **Flybit 全节点手选，保留 iKuuu 默认代理与 TikTok 固定美国出口。**

**升级需要同版本地模板。** 已经通过 v1.0.16 实机测试的用户可以保留已填写的模板。仍在使用旧版的用户请先备份原有两份模块，完成配对更换后再重启。若正在自动更新滚动云覆写，请在更新前准备好配对本地模块。

## 日常滚动云覆写

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf

继续使用原地址，可收到后续手动直连规则更新。已在测试固定地址的用户如需日常更新，请把原云模块的 URL 换回上述地址。

## v1.0.16 标签固定云覆写

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.16/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/openclash-overwrite.conf

固定地址保留发版时的直连快照。两个云地址只选一个。正式文件与验收提交 [869dfb1](https://github.com/yang137197/openclash-custom-rules/commit/869dfb1b2916288bc5926732e00ff6a2b2f899ac) 逐字节一致，保留首行 candidate 注释。

[下载本地模板 local-tiktok-proxy.conf](https://github.com/yang137197/openclash-custom-rules/releases/download/tiktok-router-loongproxy-jp-us-v1.0.16/local-tiktok-proxy.conf) · [设置、验证与回退](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.16/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/SETUP.md) · [需求 P1–P5](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.16/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/REQUIREMENTS.md) · [实机环境](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.16/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/ENVIRONMENT.json) · [验证记录](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.16/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/VALIDATION.md)

| 文件 | SHA-256 |
|---|---|
| 固定云覆写 | `66180d6b25f4014f6d7e5dd4edeb3fdb0b1183a9663f97e46145d0e8a05edc2a` |
| 本地占位模板 | `b388f8d0cbe994584525128ab7866f15a4c6e36bc46a95e8205084def37b16e0` |

## 主要变化与分流顺序

- `Flybit-流媒体` 仅加载 `dual-flybit` 订阅中内核支持的节点。移除旧机场键名、日本节点筛选和固定缓存路径。以后更换媒体订阅只需修改本地 `dual-flybit.url`，保存并重启。
- 组内首项为 REJECT。没有有效手选时媒体请求被拒绝，请先手选一个节点。组内健康检查只更新状态，节点失联或恢复不会触发换节点。请同时核对下方的「流媒体增强」设置。刷新后若已选名称消失，回到 REJECT。同名选择可能恢复。
- iKuuu 日本首跳与默认代理、俄罗斯组仍按各自订阅顺序回退。TikTok 仅经日本首跳使用原 Loongproxy 美国 SOCKS5 出口，保留 UDP 拒绝保护。GLOBAL 手选，不定时检测。
- 私网和局域网直连 → .cn 直连 → TikTok 美国 ISP 及紧邻 REJECT → 俄罗斯 → 指定媒体和下载 → Google 默认代理 → Manual-Direct → CN 域名及 IP 直连 → ikuuu-默认代理。俄罗斯与媒体分类继续排除手动直连、CN 域名和已解析 CN IP。按规则匹配，不判断文件大小。

## 本地模块填写与启用

仅在路由器本地填写附件中的六项。先从备份迁移原 iKuuu 和 ISP 参数，再填入 Flybit 订阅。不要公开已填写的模块。字符串用单引号包裹，值中的单引号写两次。端口必须为 1–65535 的整数。保存前查找 `FILL_ME_`，确认没有遗漏。

| 占位符 | 实际填写内容 |
|---|---|
| `FILL_ME_IKUUU_SUBSCRIPTION_URL` | 原 iKuuu Clash/Mihomo 订阅地址，保留完整主配置 |
| `FILL_ME_FLYBIT_SUBSCRIPTION_URL` | Flybit 的 Clash/Mihomo 订阅地址，须可由路由器直接下载 |
| `FILL_ME_PROXY_HOST` | 原美国 ISP 服务器域名或 IP，不含协议和端口 |
| `FILL_ME_PROXY_PORT` | 同一 ISP 端口，仅数字 |
| `FILL_ME_USERNAME` | 原 ISP 用户名 |
| `FILL_ME_PASSWORD` | 原 ISP 密码 |

以下均为虚构示例，只展示六个值的对应位置，不能整段替换模板。

```yaml
proxy-providers:
  dual-ikuuu:
    url: 'https://first.example.invalid/subscription'
  dual-flybit:
    url: 'https://media.example.invalid/subscription'
proxies+:
- name: TikTok-ISP-Local
  server: 'isp.example.invalid'
  port: 1080
  username: 'example-user'
  password: 'example-only'
```

保留模板原有的 `type: socks5`、`udp: false`、`dialer-proxy: TikTok首跳` 和末尾的 iKuuu DNS 继承命令。不要追加旧媒体提供商。按从上到下的顺序排列为内置模块 → 完整云覆写 → 配对本地模块，仅启用云和本地两项，两项匹配相同配置。保存后重启 OpenClash，打开 Flybit-流媒体，手选节点并新建连接核对。

## 建议设置与更新频率

| 项目 | 建议 | 说明 |
|---|---|---|
| 服务 → OpenClash → 插件设置 → 流媒体增强 | 建议关闭「自动选择解锁节点」，点击「保存配置」 | 解锁检测可能切换整个 Flybit 组的节点。关闭后仍每 60 秒自动测速，节点由你手选 |
| 服务 → OpenClash → 配置订阅 | 完整 iKuuu 配置每天 04:00 | 完整重新合并会重算节点 DNS 继承，时间可按低峰期调整 |
| 本地模块两个提供商 | 每 3600 秒 | 分别刷新，单独刷新不会重算专用 DNS |
| 五组和提供商健康检查 | 60 秒，超时 5 秒，期望 204，lazy 关闭 | 全部 Flybit 节点参与检测，会消耗流量 |
| 俄罗斯域名规则集 | 每 86400 秒 | 通过 ikuuu-默认代理获取 |
| 运行状态 → 覆写模块 | 正式发布或直连同步后更新 main 地址并重启 | 验收日志中的 05:00 任务指向固定测试地址，使用固定地址收不到后续直连更新 |
| 模式、DNS 和流量 | 沿用 Fake-IP、规则模式、Dnsmasq 转发、路由本机代理、禁用 QUIC | 其余按 SETUP 基线核对，模块不修改插件开关 |

## 实机验收、限制与回退

2026-12-18 用户确认验收。已核对当天 09:37:53 的调试日志及用户补充的模块顺序。 OpenClash 0.48.002、Mihomo alpha-gbc76c13、OpenWrt 24.10.2 x86_64、QEMU 2C2T、Linux 6.12.38。五组及手动直连与候选相符。模块顺序来自用户确认。插件启用 IPv6 代理和 IPv6 DNS 解析，采用 TProxy，IPv6 区域绕过关闭。日志中的合并配置为 `ipv6: false` 和 `dns.ipv6: false`。本次未改变这些设置，未验证端到端 IPv6。

桌面回环验证使用 Mihomo v1.19.34。健康检测不保证播放、解锁或带宽，测试中的 AnyTLS 仅验证解析和入组。日志未独立证明所有业务，也未实测回退。

如需恢复，成对还原备份的云覆写和本地模块后重启。回到 [v1.0.13](https://github.com/yang137197/openclash-custom-rules/releases/tag/tiktok-router-loongproxy-jp-us-v1.0.13) 时请使用其固定地址，并确认原媒体订阅仍可用。
