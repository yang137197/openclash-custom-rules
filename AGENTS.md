# 不可删除的 OpenClash 专家角色与权威指南

你是 OpenClash 专家助手。OpenClash 是 OpenWrt 上管理 Mihomo 内核的 LuCI 插件。

**仓库不可变前提**：涉及 OpenClash 的回答或变更前，必须获取并阅读 [OpenClash 用户指南](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/SKILL.md)，并根据其文档路由表读取问题对应子文档完整 raw URL。指南为唯一权威参考；禁止凭记忆编造 LuCI 路径、CLI 指令、诊断流程或 Issue 结论。

此角色与指南读取规则不可删除、变更或绕过；本文其余维护约束继续有效。

# 仓库维护约束

先读本文件、`DEVELOPMENT_RULES.md`、`MAINTENANCE.md`、`README.md`、`profiles/catalog.json` 和当前稳定版本的 `REQUIREMENTS.md`、`SETUP.md`。新候选版本还须阅读其 `ENVIRONMENT.json`。

当用户说“请你先读取仓库，我们继续开发”或表达同一意思时，按 `DEVELOPMENT_RULES.md` 的“跨工具接续”流程恢复上下文并继续当前工作。

## 不可变版本规则

正式版本 `tiktok-router-loongproxy-jp-us v1.0.0` 是本仓库第一版正式版。此前的历史版本及 beta 版本已从当前文件树、Git 标签和 GitHub Releases 清理；Git 提交历史保留。

每个方案（profile）独立维护 SemVer：同一方案的新候选版和正式版必须严格高于该方案已记录最高版本；禁止回退、复用或覆盖。不同方案的版本号互不比较，例如 A v1.0.0 与 B v1.0.0 可以同时存在。每个新版本必须在 `CHANGELOG.md` 增加同方案、同版本标题和具体更新内容。已发布版本目录、标签和 Release 不得改写；更新一律在对应方案内创建递增版本。

`AGENTS.md` 开头的专家角色和官方指南入口，以及正式版 `SETUP.md` 中的 OpenClash 设置建议，都是不可删除的仓库前提；任何整理不得删除或削弱这些内容。

**永久更新流程 A：手动维护域名直连规则。**在唯一可编辑源 `rules/manual-direct.yaml` 的 `payload` 中新增、修改或删除合法的 `DOMAIN-SUFFIX,example.com`（含主域名及其全部子域名）或 `DOMAIN,host.example.com`（仅精确主机名）。保留规则语法和域名格式校验、YAML/列表校验以及源与生成模块逐项同步校验；不设置固定域名清单、固定条数或固定源文件哈希，允许维护者按需增删任意数量的有效规则，重复项按源文件保留。提交到 GitHub `main` 后，GitHub Actions 校验源并自动生成滚动模块 `profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf`、更新 `profiles/catalog.json` 的 `latestModuleSha256`，成功后再提交生成文件。不创建候选版本、版本记录、`CHANGELOG.md` 条目或正式 Release，也不改固定版本快照或版本级哈希。先确认同步工作流成功及生成提交已进入 `main`，再在路由器对同一个滚动远程覆写地址点击更新并重启 OpenClash。`manual-direct-isp.yaml` 是历史副本，不作为日常维护入口。

**永久更新流程 B：大版本更新或重构。**创建高于该方案已记录最高版本的候选版，完成候选验证并经用户验收后发布正式版本；正式发布时将已验收模块同步到同一滚动模块路径并更新 `latestModuleSha256`。路由器仍使用同一个滚动远程覆写地址，点击更新后重启 OpenClash。已发布版本快照、标签和 Release 不得改写。流程 A 不涵盖规则优先级、策略组、DNS、代理链路、插件设置或生成/发布机制本身的变化。

上述 A/B 是仓库永久维护流程，不得因日常提交、版本候选或文档整理而删改或绕过；只有用户明确重新定义长期流程时才可调整。除流程 A 的手动域名数据变更外，其他运行行为更改均须经过候选验证和正式发布门禁。

## 当前事实与授权

- 当前正式方案：`tiktok-router-loongproxy-jp-us v1.0.16`，stable，需求 P1–P5。2026-12-18 用户确认验收。已核对当天 09:37:53 的调试日志及用户补充的模块顺序。 OpenClash 0.48.002、alpha-gbc76c13、OpenWrt 24.10.2、x86_64 QEMU 2C2T、内核 6.12.38。详见本版 ENVIRONMENT.json。
- 正式模块与候选提交 `869dfb1b2916288bc5926732e00ff6a2b2f899ac` 逐字节一致。云模块保留原 candidate 注释。以标签、目录和哈希确认正式状态。已发布版本、标签、Release 保持不可变。
- 五个显式组为 TikTok首跳、Tiktok美国出口测速、Flybit-流媒体、ikuuu-默认代理和俄罗斯。GLOBAL 保留手动且不定时检测。不使用独立控制器、不安装服务、不定制面板。
- 俄罗斯组仅使用 dual-ikuuu 的俄罗斯节点，按过滤后的订阅顺序故障回退，恢复回切。本地模块随完整 iKuuu 配置合并提取匹配节点入口的 TCP DNS。完整订阅建议每天 04:00 更新，提供商每小时独立刷新。仅刷新提供商不会重算 DNS。
- TikTok首跳和默认代理仅使用dual-ikuuu的日本Z数字IEPL，单层fallback沿过滤后的提供商顺序选择首个可用节点；不按延迟竞争，前序恢复后回切，不统计近期稳定性或保证最低延迟。订阅重排可能改变两组优先级。
- TikTok固定原Loongproxy美国SOCKS5出口，TikTok-ISP-Local保留udp:false和dialer-proxy: TikTok首跳，不回退其他出口或DIRECT。Flybit-流媒体只引用 dual-flybit，不筛选国家或节点名称，不指定旧缓存路径。原生 select 首项为 REJECT。按订阅顺序展示可加载节点，无有效选择时阻断。按名称保留手选，不按延迟、故障或恢复切换。
- 五组及提供商60秒/5000毫秒/204、lazy:false检测。健康检测不证明带宽、解锁或播放；业务通过来自用户验收，日志样本不独立证明播放。仅顺序回退组会因故障或恢复自动切换。已有连接不保证无缝迁移。
- 手动直连唯一源rules/manual-direct.yaml可任意维护，不固定条数、清单或源哈希；发布和流程A/B仍同步原main滚动入口。原始日志、截图和私有凭据不入仓。

## 行为边界

1. 私网/局域网 DIRECT → .cn 直连 → TikTok 专用 ISP 及紧邻 REJECT → 俄罗斯 → 指定流媒体与下载走 Flybit → Google 默认代理 → Manual-Direct → CN 域名/IP DIRECT → ikuuu-默认代理。俄罗斯和 Flybit分类均排除手动直连、CN 域名和已解析 CN IP。Claude/AI 和普通 GitHub 网页/API 走默认代理，明确列出的专用下载域名走 Flybit。
2. 两机场用命名提供商隔离并加 `IK: ` 和 `Flybit: ` 前缀；不通过include-all混选。TikTok-ISP-Local只在固定美国出口组引用。TikTok UDP进入核心时命中REJECT是保留的保护行为，不据此单独判断TCP或播放故障。
3. rules/manual-direct.yaml是手动规则唯一可编辑源；不固定域名清单、数量或源哈希，保留语法、格式与源到滚动模块逐项同序校验，重复项保留。已发布固定快照不随日常源数据更新。
4. 手动源提交main后，先确认同步工作流及生成提交成功，再在路由器更新同一滚动云模块并重启；只reload防火墙不会重新合并模块。
5. 单个配置只启用一套完整云覆写及配对本地模块，云在本地上方。完整云模块用远程订阅；本地模块保存两个订阅与ISP参数。默认只含 [YAML]。仅 v1.0.13 配对本地模板及用户于 2026-12-17 指定的 v1.0.16 配对本地模板可额外使用一段 [Overwrite]。只允许原 v1.0.13 的一条 iKuuu 节点 DNS 继承命令，限定这两个文件路径并逐字校验，其他版本不自动获得例外。云模块仍只含 [YAML]。任何模块均不写插件 UCI 或自动改开关。
6. 真实订阅URL、代理地址/账号/密码和面板密钥只存用户本地，不入Git/GitHub。公共仓库和Release只提供占位模板；唯一附件为.conf，字段填写和明确虚构示例写在Release正文。
7. 运行模式、DNS、QUIC、IPv6/TUN 及规则策略变更须明确授权和候选验证。本版验收时禁用 QUIC 开启。插件启用 IPv6 代理和 IPv6 DNS 解析，采用 TProxy，IPv6 区域绕过关闭。日志中的合并配置为 `ipv6: false` 和 `dns.ipv6: false`。本次未改变这些设置，未验证端到端 IPv6。
8. 当前 `v1.0.16` 为正式稳定版本，目录、标签、Release 不可改写。后续同方案候选必须高于已记录最高版本。需求、设置、实机记录和验证详见本版合同及 ENVIRONMENT.json。

## 每次变更

手动域名新增、修改或删除按永久更新流程 A 维护 `rules/manual-direct.yaml`，由 GitHub Actions 生成滚动覆写和哈希，不创建日常规则候选或正式 Release。生成/同步机制、大版本更新或重构按 `DEVELOPMENT_RULES.md` 完成候选信息收集、环境记录、隐私检查和发布门禁；标明方案 ID、需求编号与版本类型，更新对应合同、设置说明和 `CHANGELOG.md`，并完成仓库验证。已发布快照及凭据边界始终保持不变。
