# tiktok-router-loongproxy-jp-us v1.0.13 开发需求

2026-12-15，stable，用户已确认实机测试通过并授权发布。承接 [v1.0.12](../v1.0.12/REQUIREMENTS.md)，替代 N2 中手工填写节点域名和解析器的做法。上一正式版为 v1.0.9。

## 现场依据

用户提供的配置编辑页中，原始 iKuuu 订阅有一条匹配入口后缀的 TCP 解析策略，运行配置的节点策略为空。当前按提供商条件筛出的日本和俄罗斯节点均匹配该后缀。这只证明当时的配置差异。已获 IP 后的 TCP 超时还有其他可能原因。实机合并结果及证据范围见[验证记录](VALIDATION.md)。

## 授权和实现

- A1 只允许本版本配对本地模板使用一个 `[Overwrite]` 段，内含一行官方 `ruby_edit`。校验器限定模板路径、命令内容、段数和顺序。其他模块维持仅 `[YAML]`。不新增控制器、服务、定时脚本、订阅转换或插件开关修改。
- A2 当前原始主配置须为 iKuuu 完整 YAML，含顶层 `proxies`、`dns.nameserver-policy`。本地模块先由 `<dns>: {}` 补齐父映射，再清空节点策略，随后从合并到此时的配置中筛选。只继承 `+.域名后缀` 到带端口的 `tcp://主机:端口` 字符串或全为此格式的非空列表。端口 1–65535。按实际节点服务器域名做不区分大小写的主域或子域匹配，排除固定 ISP 及与其同后缀的规则。没有合格映射时保留空策略，使用原通用节点解析器，不沿用过期地址。
- A3 操作只写 `dns.proxy-server-nameserver-policy`。本地在下先执行，云在上后合并并保留原有普通业务 DNS。节点 DNS 按域名匹配，不识别提供商身份。若不同订阅共用入口后缀，需另行核对。没有内联节点、转换丢失策略、域名不匹配、协议改变或内核拒绝操作时均不能视为继承成功。
- A4 以 v1.0.12 的云配置及当前手动源为基准，规则内容和顺序、五个显式组、GLOBAL、提供商和健康检测不变。TikTok 首跳为 iKuuu 日本 IEPL 顺序回退，TikTok-ISP-Local 经该首跳连接原美国 SOCKS5 出口，保留 udp:false 和原有 REJECT。保留俄罗斯、良心云流媒体、iKuuu 默认、.cn 和手动直连。手动规则依旧按流程 A 维护，无固定数量或哈希要求。
- A5 更新频率按下表执行。由维护者在路由器手动调整，未经实机核对不声称已经生效。
- A6 本地用官方合并器验证更新、撤销、格式异常和无关后缀，再用真实 Mihomo 与回环服务验证 DNS 及分流。实机由用户核对运行配置、计划执行、连续健康检测、实际业务及配对回退。需本版脱敏日志、模块顺序和用户验收后才可发布。

## 正式版分流与故障回退

从 v1.0.9 升级时同时获得[俄罗斯分流](../v1.0.10/REQUIREMENTS.md)和[.cn 直连](../v1.0.11/REQUIREMENTS.md)。v1.0.13 沿用 v1.0.12 路由逻辑。只要内核识别到以 `.cn` 结尾的域名，该域名优先直连，不区分大小写。仅有目标 IP 时无法执行域名后缀匹配。

1. 私网、局域网及 .cn 直连。随后匹配 TikTok 专用 ISP 及紧邻的 REJECT。TikTok首跳只使用 dual-ikuuu 的日本 Z 数字 IEPL。Tiktok美国出口测速只含 TikTok-ISP-Local，固定美国出口，不切换至其他出口或直连。
2. 俄罗斯组仅用 dual-ikuuu 的俄罗斯节点，覆盖 Ozon、VK 等。良心云-日本专线流媒体仅用 dual-liangxinyun，专线流媒体 01–99 在前，高速 CUCM 01–99 在后，按编号排序。匹配范围包括指定流媒体、Telegram、游戏平台、网盘和专用 GitHub 下载域名。两类规则均排除 Manual-Direct、CN 域名和已解析的 CN IP。
3. Google 类规则进入 ikuuu-默认代理，再处理 Manual-Direct、CN 域名/IP 直连。剩余流量进入 ikuuu-默认代理，仅用 iKuuu 日本 Z 数字 IEPL。
4. 三个 iKuuu 组在各自过滤后的提供商顺序内回退。良心云按上述编号顺序回退。均选择首个可用节点，前序恢复即回切，不按延迟排名，不保证旧连接迁移。GLOBAL 保留手动。

## 更新频率

| 对象 | 频率与触发条件 | 影响 |
|---|---|---|
| OpenClash 完整配置订阅 | 建议开启自动更新，预约，每天 04:00，按路由器本地时间 | 当前文件发生变化时可触发重启和重新合并，已有连接可能短暂中断 |
| iKuuu 与良心云节点 | 每 3600 秒，提供商独立刷新 | 不会重算 DNS 映射 |
| 节点专用 DNS | 每次处理完整配置覆写时重新提取 | 未变更或下载失败时没有新的映射。两次刷新之间可能短暂不同步 |
| 五个业务组及提供商 | 每 60 秒，超时 5000 毫秒，期望 HTTP 204，lazy:false | GLOBAL 不定时检测，固定 ISP 不自动更换出口 |
| 俄罗斯域名集 | 86400 秒 | 保持既有规则集刷新周期 |

原预约为每周一 00:00。每天 04:00 是为减少使用期间重启而选的建议时间，可按实际业务调整。v0.48.002 的完整配置预约属于全局设置，适用于启用的配置订阅。云覆写地址的更新与机场订阅更新相互独立。固定提交不会随 main 漂移。

## 技术依据

- [官方覆写模块 §16.1、§16.2.2](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/16-overwrite-module-format.md) 与 [动态覆写 §17.3.6](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/17-overwrite-module-examples.md)。
- [官方配置订阅 §12.1–12.3](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/12-subscribe-config.md)。目标插件版本的调度范围以 [v0.48.002 页面源码](https://raw.githubusercontent.com/vernesong/OpenClash/e553e82e01c697aefbe1555261a503f425e00ccd/luci-app-openclash/luasrc/model/cbi/openclash/config-subscribe.lua) 和 [订阅更新脚本](https://raw.githubusercontent.com/vernesong/OpenClash/e553e82e01c697aefbe1555261a503f425e00ccd/luci-app-openclash/root/usr/share/openclash/openclash.sh) 为准。
- [Mihomo 节点解析规则](https://wiki.metacubex.one/config/dns/) 与 [节点提供商解析源码](https://github.com/MetaCubeX/mihomo/blob/bc76c1398c6e70089367a30169d0df7c7f77c42d/adapter/provider/provider.go)。
