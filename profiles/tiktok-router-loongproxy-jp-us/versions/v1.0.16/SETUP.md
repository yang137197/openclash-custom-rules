# v1.0.16 正式版配对与回退

tiktok-router-loongproxy-jp-us · stable · 2026-12-18

**已使用 v1.0.16 固定测试链接的用户可保留已填写的同版本地模块。需要后续直连更新时，将完整云覆写切回原 main 滚动地址，更新后重启 OpenClash。旧版用户请在同一次重启前更换云覆写和本地模板，避免提供商键名不匹配。**

## 日常滚动订阅

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf

## 标签固定订阅

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.16/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/openclash-overwrite.conf

两个地址任选其一，更新原有完整云覆写。固定链接保留发版时的手动直连快照。正式文件与验收提交 `869dfb1` 相同，首行保留 candidate 注释。

[下载正式本地模板](https://github.com/yang137197/openclash-custom-rules/releases/download/tiktok-router-loongproxy-jp-us-v1.0.16/local-tiktok-proxy.conf) · [仓库占位模板](local-tiktok-proxy.conf) · [完整云覆写文件](openclash-overwrite.conf) · [验证结果与 SHA-256](VALIDATION.md)

云模块用订阅链接，本地模块只在设备上填写。不要将云文件上传为第二个本地模块，不要与旧版交叉配对。

## 先核对模板

v1.0.15 沿用了 v1.0.13 本地模板，靠云覆写删除旧筛选和缓存路径。v1.0.16 直接使用同名的 `dual-flybit` 提供商和组内引用，两份文件必须同时换。不要把旧提供商段追加到新模板。

**只在路由器本地填写以下六项**。保留仓库文件中的占位符，真实值和填好的文件不得上传、截图或提交。字符串用 YAML 单引号包裹，值中的单引号写成两个单引号，端口填写整数。

| 占位符 | 本地填写内容 |
|---|---|
| `FILL_ME_IKUUU_SUBSCRIPTION_URL` | 原 iKuuu 订阅地址，与原主配置配套 |
| `FILL_ME_FLYBIT_SUBSCRIPTION_URL` | Flybit 的 Clash/Mihomo 订阅地址，替换原媒体订阅 |
| `FILL_ME_PROXY_HOST` | 原美国 ISP SOCKS5 主机名或 IP，不填协议和端口 |
| `FILL_ME_PROXY_PORT` | 同一 ISP 的端口，1–65535，不加引号 |
| `FILL_ME_USERNAME` | 原 ISP 用户名 |
| `FILL_ME_PASSWORD` | 原 ISP 密码 |

保留 `dual-ikuuu` 的路径、筛选和末尾的 `[Overwrite]` 原文。云覆写会将 iKuuu 的筛选扩展到日本 Z 数字 IEPL 与俄罗斯节点。`dual-flybit` 没有 `filter` 或固定 `path`，组的 `use` 仅含 `dual-flybit`。本地 `proxies+` 只有 TikTok 的 ISP 条目。无需填写任何媒体节点名称、服务器或密码。

## 应用与实机验证

**建议先关闭「自动选择解锁节点」。** 进入 **服务 → OpenClash → 插件设置 → 流媒体增强**，取消勾选这个总开关，点击「保存配置」。该设置对所有平台生效，云覆写和本地模板都不会替你修改它。

Netflix、Disney+ 和 HBO Max 共用 `Flybit-流媒体`。即使面板显示「手动选择」，[OpenClash 的解锁检测](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/09-settings-dns-ac-ipv6.md)也可能为了测试某个平台而切换整个组的节点。关闭自动解锁后，每 60 秒的健康检查仍会更新延迟和可用性。若当前节点无法播放，请在组内手选其他节点。

1. 私下备份原配对模块、匹配配置、版本、顺序及启用状态。保留 iKuuu 完整主订阅。先检查 Flybit URL 可由路由器 DIRECT 下载，推荐顶层包含 `proxies` 的 Mihomo YAML，节点名称唯一且类型受目标内核支持。
2. 用上述滚动地址或标签固定地址更新完整云覆写，核对下载的文件头为 `# v1.0.16 candidate: Flybit manual selector (dual-flybit)`。用本版本地模板整体替换旧本地模块并填写六项。完成两个模块的替换后再应用，不在中间状态重启。
3. 从上到下为内置模块 → 本版完整云覆写 → 本版配对本地模块。仅启用云和本地两项，匹配同一配置。保存并重启 OpenClash，现有连接可能中断。之后若仅换媒体源，修改本地 `dual-flybit.url` 并保存、重启。
4. 核对运行配置中两个提供商为 `dual-ikuuu`、`dual-flybit`，组内只有 REJECT 与该 Flybit 订阅的可加载节点。没有有效历史选择时首次为 REJECT。有同名历史选择时请核对实际出口，必要时先勾选 REJECT。
5. 手选一个非首位节点，观察至少两轮检测。新建播放和下载连接，检查日志命中 `Flybit-流媒体` 及所选节点。手选另一节点再新建连接。核对普通代理、俄罗斯、TikTok 日本首跳至原美国 ISP、.cn 和手动直连。请记录模块顺序、时间及版本，调试日志须遮盖订阅链接、令牌、节点地址、账号、IP 和密钥。

若只看到 REJECT，先检查实际下载结果和提供商节点数。若仍见旧节点，核对生效文件版本、启用顺序、实际 URL 和缓存刷新结果，避免凭节点名前缀判断来源。测速失败不会切换节点，当前节点失效时需手选。全部节点参与测速会消耗流量。若订阅包含按代理格式提供的说明条目，这些条目也可能显示。

## 回退

异常时成对恢复备份中的原云覆写和本地模块，恢复原顺序、匹配配置及启用状态，重启 OpenClash 并检查原业务。旧模板的第二提供商键名与本版不同，单独回退一份会造成引用不匹配。

回到上一正式版时请使用 [v1.0.13 固定云覆写](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/openclash-overwrite.conf) 与原本地模块备份。旧方案依赖原媒体订阅及日本筛选，先确认来源可用。不能用 main 滚动链接回退。

## 建议设置与更新频率

| 项目 | 建议 | 说明 |
|---|---|---|
| iKuuu 完整主订阅 | 每天 04:00 | 「服务 → OpenClash → 配置订阅」开启自动更新，预约选每天 04:00。作用于启用的配置订阅，可改为其他低峰时间 |
| 两个节点提供商 | 每 3600 秒 | 各自刷新。单独刷新不重算 DNS，完整主配置重新合并才会继承最新专用 DNS |
| 五个业务组与提供商 | 每 60 秒，超时 5 秒，期望 204，lazy 关闭 | GLOBAL 保留手选，不定时检测 |
| 俄罗斯域名规则集 | 每 86400 秒 | 通过 ikuuu-默认代理获取 |
| 正式滚动云覆写 | 正式发布或直连同步成功后按需更新 | 更新后重启。仅更换第二机场无须更新云模块 |

## OpenClash 设置建议

保留原正式版建议。必须使用同版配对模块并保留所列规则依赖，其他开关为建议。模块不写UCI，不改现有稳定开关。下表供新安装或恢复默认核对，路径在“服务→OpenClash”下，依据官方指南08/09/10/11和原正式版基线。

| 页面 | 设置 | 建议与条件 |
|---|---|---|
| 插件设置→模式设置 | 运行/代理模式 | 原基线Fake-IP增强、规则模式。本版不改已有TUN/混合模式 |
| 同上 | UDP转发 | 沿用实际值。ISP udp:false不变 |
| 同上 | 旁路网关兼容 | 主路由/回程正常建议关闭，只按回程证据调整 |
| 插件设置→流量控制 | 路由器本机代理 | 原建议开启。显式DIRECT拉订阅需单独验证 |
| 同上 | 绕过指定区域IPv4 | 原基线大陆，数据源MetaCubeX cn.mrs。不改 |
| 同上 | 禁用QUIC | 原建议开启。沿用实际值 |
| 同上 | 绕过服务器地址/仅允许内网访问 | 原建议开启。沿用基线 |
| 同上 | 仅允许常用端口 | 原建议关闭。沿用基线 |
| 插件设置 → 流媒体增强 | 自动选择解锁节点 | **建议关闭**，避免定时解锁检测改动 Flybit 手选结果。保留节点自动测速 |
| 插件设置→IPv6设置 | IPv6代理/DNS/区域绕过 | 原建议关闭。不因升级改现状，不宣称全网IPv6关闭 |
| 插件设置→DNS设置 | 本地DNS劫持 | 原基线Dnsmasq转发。客户端使用路由器DNS |
| 覆写设置→DNS设置 | 自定义上游/遵守路由规则/Fake-IP持久化 | 原基线开启。普通及直连解析器不变，入口策略由本地模块从完整订阅提取 |
| 同上 | 附加上游/追加默认DNS/Fallback | 原基线关闭，由完整云模块管理 |
| 同上 | 自定义Fake-IP-Filter | 原基线开启、rule模式，保留TikTok/Google优先Fake-IP |
| 覆写设置→Meta设置 | 嗅探/纯IP嗅探/进程查找 | 原基线前两项开启、进程查找off |
| 覆写设置→规则设置 | 仅代理命中规则/额外本地规则 | 原基线关闭。已有额外规则需核对优先级 |
| 插件设置→GEO数据库/大陆白名单订阅 | GeoSite/GeoIP/CN provider | 保持可用。保留private/tiktok/google/CN和Telegram依赖 |

## 实机环境与差异

验收环境为 OpenClash 0.48.002、Mihomo alpha-gbc76c13、OpenWrt 24.10.2 x86_64、内核 6.12.38。插件启用 IPv6 代理和 IPv6 DNS 解析，采用 TProxy，IPv6 区域绕过关闭。日志中的合并配置为 `ipv6: false` 和 `dns.ipv6: false`。本次未改变这些设置，未验证端到端 IPv6。 见[环境记录](ENVIRONMENT.json)。

验收日志包含每天 04:00 的配置订阅任务以及 05:00 的固定测试云覆写任务。若要接收后续手动直连更新，核对云订阅已切换为 main。设置定时更新时避免同一时刻下载，建议低峰期执行。

[官方覆写模块说明](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/16-overwrite-module-format.md) · [配置订阅说明](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/12-subscribe-config.md) · [需求与边界](REQUIREMENTS.md)
