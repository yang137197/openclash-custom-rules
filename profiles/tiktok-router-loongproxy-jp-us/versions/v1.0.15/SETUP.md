# v1.0.15 直接更换 Flybit 与手动选节点

tiktok-router-loongproxy-jp-us · candidate · 2026-12-17。可直接从 v1.0.13 或 v1.0.14 切换。请在同一次重启前改好云覆写和本地 URL。首次使用需手选节点才能播放或下载。

## 固定测试订阅地址

复制下面的地址到完整云覆写的订阅设置。地址锁定已通过本地验证的提交 `5f03bef`。Flybit 私人订阅只填在本地模块中。

```text
https://raw.githubusercontent.com/yang137197/openclash-custom-rules/5f03bef5e81807968ca2c1091998dd43efe9622a/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.15/openclash-overwrite.conf
```

## 一次完成升级

1. 在本地记下现有模块顺序、匹配路径与启用状态，保管好需要的回退资料。无需启用或额外配置良心云。不要分享私人订阅或已填写的本地模块。
2. 打开「服务 → OpenClash → 运行状态 → 覆写模块」，将原完整云模块的订阅地址换为本候选固定链接，确认已下载 [v1.0.15 云模块](openclash-overwrite.conf)。文件开头是 `# v1.0.15 candidate: Flybit manual media selector`。若仍显示 v1.0.13 或 v1.0.14，先不要应用。SHA-256 为 `f74d5015f0d8927d5b1ca38c94ea7eebee1a4f28c62399a042033c6a867719be`。
3. 保留现有 [v1.0.13 配对本地模块](../v1.0.13/local-tiktok-proxy.conf)。在 `[YAML]` 段找到 `proxy-providers → dual-liangxinyun → url`，只将该值换成自己的 Flybit Clash/Mihomo 订阅链接，字符串用引号包裹，保持缩进。不要额外新增提供商，不改键名，不留两个 URL。不要改 `dual-ikuuu`、iKuuu 完整主订阅、美国 ISP 或 `[Overwrite]`。
4. 从上到下为内置模块、v1.0.15 完整云覆写、原配对本地模块。只启用云和本地两项，匹配同一配置。保存并重启 OpenClash，现有连接会中断。仅刷新提供商无法应用本地 URL 修改。
5. 在面板打开 **Flybit-流媒体**。第一次启动应选中 **REJECT**。点选一个带 `Flybit: ` 前缀的可用节点，再打开新的媒体连接。手选前拒绝流量是预期行为。节点超时时请手动改选。

## 为什么原 filter 可以留在本地

模块按界面从下往上合并。原本地模板写入的 `filter` 是字符串，上方云覆写中的 `filter-: null` 会删除这个字段。`path-: null` 同时删除原固定缓存路径。新组本身也不带筛选条件。使用新订阅地址重新加载后，无需改本地正则表达式，也无需下载原机场订阅。

推荐使用路由器通过 DIRECT 可直接获取、含顶层 `proxies` 的 Mihomo YAML，节点须为当前内核所支持，节点名应唯一。营销提示若以代理形式存在也可能出现在列表。自动测速会遍历全部节点，消耗取决于节点数量与订阅计费方式。

## 核对及验收

| 位置 | 通过条件 |
|---|---|
| 配置管理中的运行配置 | 第二提供商 URL 为 Flybit，无旧日本筛选和 `./proxy_provider/dual-liangxinyun.yaml` 固定路径。iKuuu 专用 DNS 继承不变 |
| 面板 | 仅 REJECT 和第二订阅的可加载节点，顺序与订阅相符。选择非首个节点，观察两轮自动测速，选择不变 |
| 运行日志及实际业务 | 新建的 YouTube、Netflix 或原指定下载连接命中 Flybit-流媒体，并使用所选节点。核对实际播放和下载。改选另一个可用节点，再建连接核对 |
| 其他分流 | TikTok 仍经日本首跳到原美国 ISP，普通代理、俄罗斯、.cn 与手动直连正常 |
| 验收记录 | 记录模块顺序、测试时间、版本、运行结果及脱敏调试日志。遮盖机场地址、令牌、入口、IP、ISP 凭据和面板密钥 |

如果只看到 REJECT，请先核对运行配置中的第二 URL、提供商下载结果和实际节点数。前缀只用于区分显示，无法验证订阅身份。不要通过将组切到 DIRECT 来绕过异常。无需主动破坏真实节点以测试异常。

## 回退

若升级失败，恢复升级前云覆写和对应的本地配置，恢复原匹配路径、顺序及启用状态，重启并复测。原 v1.0.13 带日本筛选，单独回退其云模块可能筛空 Flybit。若只需取消手选模式且希望继续使用 Flybit，可保留当前 Flybit URL，改用 [v1.0.14 固定测试云覆写](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/580622ae99651409d1a6ce83b2fd385921da0712/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.14/openclash-overwrite.conf)，重启后会改为自动顺序回退。v1.0.14 同样属于候选版。

## 建议设置与更新频率

| 项目 | 建议 | 说明 |
|---|---|---|
| iKuuu 完整主订阅 | 每天 04:00 | 「服务 → OpenClash → 配置订阅」开启自动更新，预约选每天 04:00。作用于启用的配置订阅，可改为其他低峰时间 |
| 两个节点提供商 | 每 3600 秒 | 各自刷新。单独刷新不重算 DNS，完整主配置重新合并才会继承最新专用 DNS |
| 五个业务组与提供商 | 每 60 秒，超时 5 秒，期望 204，lazy 关闭 | GLOBAL 保留手选，不定时检测 |
| 俄罗斯域名规则集 | 每 86400 秒 | 通过 ikuuu-默认代理获取 |
| 正式滚动云覆写 | 正式发布或直连同步成功后按需更新 | 更新后重启。仅更换第二机场无须更新云模块 |

## OpenClash 设置建议

保留原正式版建议。不写UCI，不改现有稳定开关。下表供新安装或恢复默认核对，路径在“服务→OpenClash”下，依据官方指南08/09/10/11和原正式版基线。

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
| 插件设置→IPv6设置 | IPv6代理/DNS/区域绕过 | 原建议关闭。不因升级改现状，不宣称全网IPv6关闭 |
| 插件设置→DNS设置 | 本地DNS劫持 | 原基线Dnsmasq转发。客户端使用路由器DNS |
| 覆写设置→DNS设置 | 自定义上游/遵守路由规则/Fake-IP持久化 | 原基线开启。普通及直连解析器不变，入口策略由本地模块从完整订阅提取 |
| 同上 | 附加上游/追加默认DNS/Fallback | 原基线关闭，由完整云模块管理 |
| 同上 | 自定义Fake-IP-Filter | 原基线开启、rule模式，保留TikTok/Google优先Fake-IP |
| 覆写设置→Meta设置 | 嗅探/纯IP嗅探/进程查找 | 原基线前两项开启、进程查找off |
| 覆写设置→规则设置 | 仅代理命中规则/额外本地规则 | 原基线关闭。已有额外规则需核对优先级 |
| 插件设置→GEO数据库/大陆白名单订阅 | GeoSite/GeoIP/CN provider | 保持可用。保留private/tiktok/google/CN和Telegram依赖 |

用户确认目标环境沿用 OpenClash 0.48.002、Mihomo alpha-gbc76c13、OpenWrt 24.10.2 x86_64。详见[环境记录](ENVIRONMENT.json)。本版尚待实机验证。

[官方覆写模块 `16.1.1、`16.2.3](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/16-overwrite-module-format.md) · [配置管理 `12.4](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/12-subscribe-config.md) · [Mihomo 手动选择](https://wiki.metacubex.one/config/proxy-groups/select/) · [需求与边界](REQUIREMENTS.md)
