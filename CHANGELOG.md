# 版本记录

## tiktok-router-loongproxy-jp-us v1.0.16 — stable (2026-12-18)

- P1–P2 新增成对的本地模板与云覆写，媒体订阅统一改用 `dual-flybit`。删除良心云键名、占位符、旧缓存路径、节点筛选、前缀及云端兼容补丁。仅接收 Flybit 的全部可加载节点。
- P3–P4 保留 Flybit-流媒体手选、首项 REJECT 及自动测速，保持 iKuuu、TikTok、俄罗斯与直连分流。限定新模板逐字复用 v1.0.13 的单行 DNS 继承命令。
- P3 补充[手选设置](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/SETUP.md#openclash-设置建议)。建议在 OpenClash 的「流媒体增强」中关闭「自动选择解锁节点」，保留每 60 秒的节点健康检查。
- P5 增加混用版本拦截、官方合并、旧缓存、手选故障和历史版本回归检查。2026-12-18 用户确认验收。已核对当天 09:37:53 的调试日志及用户补充的模块顺序。 已将通过验收的云覆写同步至原滚动路径。旧版本升级必须同时更换本地模板。[配对说明](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/SETUP.md)

## tiktok-router-loongproxy-jp-us v1.0.15 — candidate (2026-12-17)

- F1–F2 第二订阅直接改为 Flybit，不先加载良心云。复用 v1.0.13 本地模块，在云端合并时删除旧筛选和缓存路径。「Flybit-流媒体」只含阻断项和 Flybit 全部可加载节点，使用原订阅顺序。
- F3–F4 仅媒体组改为手动 select，REJECT 首位。定时测速保留，故障和恢复不切换。沿用原媒体规则的匹配条件及优先级，其他组、DNS、TikTok 和直连不变。
- F5 增加原模板直接换源和手选回归，覆盖首次阻断、选中节点失败、恢复、删除及重新选择。待实机验证。v1.0.14 固定测试快照与正式滚动入口保留。

## tiktok-router-loongproxy-jp-us v1.0.14 — candidate (2026-12-17)

- M1–M2 复用 v1.0.13 本地模板，首次升级云覆写后仅改第二提供商的订阅地址即可换源。删除日本限定和固定缓存路径，节点统一加 `MEDIA: ` 前缀。
- M3–M4 「流媒体与下载」接纳所选订阅全部可加载节点。保留原日本专线和高速编号优先，其余按订阅顺序回退。只更新原媒体规则的目标组名，保持 TikTok、iKuuu 默认代理、俄罗斯、DNS 与手动直连机制。
- M5 增加官方合并、真实内核回环换源、空组拒绝与回退验证。待实机验收，未修改正式滚动入口和既有版本。

## tiktok-router-loongproxy-jp-us v1.0.13 — stable (2026-12-15)

- A1–A3 允许本地模块的单条官方 [Overwrite] 操作从 iKuuu 完整订阅自动提取入口 TCP DNS。撤销旧的手填映射，过滤无关域名和无效端口，缺失时保留通用节点解析。
- A4–A5 保留五个策略组、TikTok 固定出口、俄罗斯、良心云、.cn 及手动直连规则。建议完整订阅每天 04:00 更新，提供商每小时刷新，健康检查每 60 秒。模块不写 UCI。
- A6 仅此版本本地模板允许指定命令。新增官方合并、映射轮换、异常输入和核心分流回归。用户确认本版测试通过，2026-12-15 授权发布。已核对 2026-12-14 21:56:02 调试日志及用户补充的模块顺序。云与本地模板均沿用 0cbc423 原文件，滚动入口同步本版。实际预约执行、DNS 轮换及成对回退未单独取证。

## tiktok-router-loongproxy-jp-us v1.0.12 — candidate (2026-12-14)

- 解决完整云模块清空本地节点 DNS 策略的问题。保留公共节点解析器，使用本地模板按 iKuuu 入口域名后缀指定 TCP DNS。专用地址不入仓。
- 本地模板先初始化 DNS 映射，兼容原配置缺少 DNS 段的合并。云模块和本地模块须配对更新，含 v1.0.11 配对回退步骤。
- 增加官方合并、旧版冲突复现、回环 TCP DNS 与其他节点解析隔离验证。保持五组、TikTok 美国出口、俄罗斯、良心云、.cn 与手动直连、健康检查参数不变。真实线路改善和回退待实机验证，滚动入口仍为 v1.0.9。

## tiktok-router-loongproxy-jp-us v1.0.11 — candidate (2026-12-14)

- 在v1.0.10俄罗斯候选上增加DOMAIN-REGEX,(?i)[.]cn[.]?$,DIRECT（不区分大小写并兼容DNS根点），位于局域网直连之后、全部业务代理之前；覆盖核心可识别的.cn目标，不依赖CN分类/IP，不误匹配相似非.cn域名。
- 原规则列表其余顺序、五组、本地模板、固定TikTok链路、DNS及插件设置不变；保留main最新手动直连清单，不修改源或正式滚动。
- 将候选Manual-Direct块序列化至提供商末尾，兼容永久流程A既有生成器并防止日常同步截断俄罗斯提供商；不改生成机制或提供商语义。
- 增加范围、日常源同步及真实核心.cn边界/优先级回归；候选待用户实机测试，正式版仍v1.0.9，历史快照不变。

## tiktok-router-loongproxy-jp-us v1.0.10 — candidate (2026-12-04)

- 新增俄罗斯组，仅iKuuu俄罗斯相关节点，沿默认代理的顺序fallback、故障向后及恢复回切。
- 新增.ru/.рф、Ozon/VK关键域名和自动更新的俄罗斯服务MRS分类，优先于流媒体，保留TikTok及Manual-Direct/CN边界。
- 云仅扩展iKuuu提供商名称过滤；原四组、本地模板、直连源和插件设置不变，不安装服务。
- 增加官方合并、实际MRS域名匹配、隔离及故障/恢复测试；待实机验收，正式滚动及历史快照不变。

## tiktok-router-loongproxy-jp-us v1.0.9 — stable (2026-12-04)

- 用户明确保留无控制器约束，接受原生按顺序故障回退；不承诺近期稳定性筛选、最低延迟或故障后不回切。
- TikTok首跳、ikuuu-默认代理由 url-test 改为单层 fallback，移除 tolerance；两组按过滤后的提供商顺序故障转移、前序恢复后回切。良心云原有编号顺序回退保持。
- 四组自动检测参数、固定美国ISP、GLOBAL手动不检测、节点筛选、机场隔离、DNS、路由及手动直连源保持；不安装服务或更换核心。
- 新增范围校验、故障与恢复的原生核心合成测试入口、候选合同及回退说明；用户于2026-12-04确认验收并授权发布；已核对同日10:16:59调试日志及模块截图，正式运行文件与所测2c2d856原字节相同，同步原main滚动入口。

## tiktok-router-loongproxy-jp-us v1.0.8 — stable (2026-11-26)

- 沿现有v1.0.7迭代的原生双订阅重构：四个显式组，iKuuu最低延迟自动选择，Loongproxy固定美国出口，良心云专线/高速按编号顺序故障切换及恢复。
- 新增流媒体/下载分流，Claude与普通代理转iKuuu；保持手动直连源、已发布快照及正式滚动入口。
- 提供私有占位模板、设置/验收/完整回退文档、原生合成网络回归；用户确认验收并提供本轮调试日志/模块顺序截图，不安装控制器或服务。

## tiktok-router-loongproxy-jp-us v1.0.7 — 2026-10-28

- 状态：stable。用户于 2026-10-28 确认 v1.0.7 验收通过。将 `rules/manual-direct.yaml` 设为唯一可编辑手动直连规则源；保留规则语法/域名格式及同步一致性校验，但不固定清单、条数或源哈希，维护者可随时增删有效规则。
- GitHub Actions 在 `main` 校验源文件并生成滚动远程覆写的 inline payload 和 SHA-256；同步完成后 OpenClash 继续使用同一个远程地址，点击更新并重启生效。日常规则数据变化不创建候选版本或 Release。
- 将旧源中 46 条 `DOMAIN` 记录规范为 `DOMAIN-SUFFIX`，与 v1.0.6 inline provider 的后缀匹配语义一致；将 Huzhou 源条目并入该 provider，不改变其他策略、DNS、出口、规则优先级或插件设置。用户确认 v1.0.7 验收通过；环境元数据复用 v1.0.6，未提供 v1.0.7 新调试日志。

## tiktok-router-loongproxy-jp-us v1.0.6 — 2026-10-28

- 状态：stable。用户确认候选实机验收通过并授权正式发布。新增 `DOMAIN-SUFFIX,huzhou.host,DIRECT`，覆盖主域名及全部子域名；规则来源登记在 `rules/manual-direct.yaml`。这不改变永久流程 A 对后续手动域名新增的默认方式。
- 2026-10-28 OpenClash 调试日志确认目标环境、有效配置中的 Huzhou 后缀规则及主域名访问命中 DIRECT；用户确认主域名和子域名验收通过。日志未记录子域名连接。实际“禁用 QUIC”为停用，与 SETUP 建议不同；本版本不改此设置。
- 发布后将验收模块同步到同一 `main` 滚动覆写入口并更新哈希；v1.0.5 及更早已发布版本快照、标签和 Release 不变。原始调试日志不入仓。

## tiktok-router-loongproxy-jp-us v1.0.5 — 2026-10-24

- 状态：stable，用户明确授权正式发布。仅将本地 SOCKS5 模板附件改为 OpenClash 本地上传器支持的 `.conf` 扩展名；模板正文和云覆写与 v1.0.4 一致，不改变分流、凭据字段或首跳链路。
- 环境记录复用已验收的 v1.0.4 快照；路由器本地文件选择器本次未实测，不声称该项实机验收通过。v1.0.4 Release 附件、标签和目录保持不变，旧附件 `.conf.example` 使用前可改名为 `.conf`。
- 发布唯一 `.conf` 占位模板并在 Release 正文说明字段映射和虚构填写示例；真实 ISP 凭据仍只保存在路由器本地。

## tiktok-router-loongproxy-jp-us v1.0.4 — 2026-10-22

- 状态：stable。用户于 2026-10-22 确认实机验收通过；调试日志环境信息、活动配置标识、设置基线及用户确认的模块顺序已记入 `ENVIRONMENT.json`，原始日志未入仓。
- 新增 J15：Claude/Anthropic 第一方域名继续走 TikTok-ISP；`github.com`、`githubusercontent.com` 与 `githubassets.com` 改走美国组，避免 GitHub 下载经过受限带宽 ISP。保持 iKuuu 日本首跳、失败关闭和 129 条 Manual-Direct；v1.0.0 发布快照不改写。
- 验收记录不包含可复核的时延/下载速度指标；本版本不宣称 GitHub 延迟或无线端加载已恢复。

## tiktok-router-loongproxy-jp-us v1.0.3 — 2026-10-20

- 状态：candidate，等待用户实机验证。沿用 v1.0.2 的 Claude Code 官方端点规则，并新增 J14：Claude 网页相关 Anthropic/Claude 第一方域名后缀统一走 TikTok-ISP；补齐官方文档中的 `claudemcpcontent.com` 交互组件域名。
- 保持 iKuuu 日本首跳与 Loongproxy 美国静态 ISP 链路；共享第三方 CDN 不整体改道，规则命中不作为公网出口 IP 恒定的证明。v1.0.0 稳定版和 v1.0.1/v1.0.2 候选快照不改写。
- 依据：[Anthropic 官方网络配置文档](https://code.claude.com/docs/en/network-config)，包括 Claude Code 网络访问表及 Claude Desktop/网页端点说明。

## tiktok-router-loongproxy-jp-us v1.0.2 — 2026-10-20

- 状态：candidate，等待用户实机验证。新增 J13：Claude Code 官方文档列出的端点域名按规则走 TikTok-ISP，测试链接位于候选分支。该测试按域名作用于所有客户端；不修改稳定 v1.0.0、滚动入口、ISP 凭据或本地模块；不包含仍待验收的 v1.0.1 Samsung J12。官方来源：https://code.claude.com/docs/en/corporate-proxy。

## tiktok-router-loongproxy-jp-us v1.0.1 — 2026-10-17

状态：candidate；影响 J12。用户提供的连接日志显示 `update.kies.samsung.com` 命中 `MATCH → 美国`，候选尚未实机验收。

- 新增精确规则 `DOMAIN,update.kies.samsung.com,DIRECT`，范围仅限该完整主机名。
- 保持 v1.0.0 发布快照、129 条 Manual-Direct、其他分流和 iKuuu 日本首跳链路不变。

## Release 固定覆写链接展示 — 2026-10-17

- 在 v1.0.0 Release 正文单独展示完整、标签固定的覆写订阅 URL，并保留模块 SHA-256。
- 在根 README、方案 README、Release 模板及开发规则中统一固定地址的展示要求；滚动 `main` 地址与固定版本地址分别说明。

## v1.0.0 Release 排版与模板说明 — 2026-10-17

- 修正 GitHub Release 正文的 Markdown 标题、段落和列表换行，恢复清晰的字体层级和排版。
- Release 只保留一个与标签文件一致的本地模块模板；字段对应和虚构填写示例直接写在正文，不另附注释模板或独立填写指南。
- 保留 v1.0.0 标签源码和原始模板附件逐字节不变，删除此前新增的辅助文件与 Release 附件。

## 仓库开发流程 — 2026-10-17

- 新增跨工具开发规则和统一接续提示词；用户需求、已接受建议、候选状态和验收证据必须能从仓库读取。
- 明确不同方案独立维护 SemVer、固定覆写链接和 Release；根 README 作为方案总览目录。
- 新增候选需求收集单、环境记录和 Release 说明模板；行为变更的 stable 发布必须具备对应调试日志来源、准确环境版本及实机验收确认，原始日志不得提交。
- 明确需要本地节点模块的正式 Release 必须提供独立下载的占位模板、附件 SHA-256 和标签固定填写说明；自动源码归档不能替代模板附件。本次按用户要求为 v1.0.0 Release 补充模板附件。
- 扩展版本校验器，允许多个独立 profile 和仅有候选版的新方案，并逐方案检查版本递增、环境记录、环境复用来源、固定 Release 链接及原始调试日志误提交。日志检查只针对 Git 跟踪或未忽略的待提交文件；首个正式版 v1.0.0 保持不可变，作为没有环境清单的历史基线。

## tiktok-router-loongproxy-jp-us v1.0.0 — 2026-10-16

状态：stable。用户确认 CatWrt/OpenClash 实机验收通过并授权正式发布。影响 J3/J4/J6/J8–J11；按用户总体确认记录验收，不补造逐项日志。

- 正式链路前提：TikTok 的 Loongproxy 美国 SOCKS5 必须经用户手选的 iKuuu 日本节点建立链式代理；不得改成美国或其他机场首跳，不得回退机场/DIRECT。
- 日本组自动纳入已加载的顶层节点与代理提供商中名称含 `jp`、`日本`、`Japan` 或 🇯🇵 的节点；实际首跳手选，缺节点时 REJECT。
- 稳定入口切换为 main 上的本方案；唯一当前维护方案为日本首跳链路。移除未发布的美国首跳 Loongproxy 候选，避免与强制链路前提冲突。
- 保留全部 129 条原始人工规则及 DOMAIN-SUFFIX 副本；云模块 inline 与源一致，只需刷新云模块并重启。真实 ISP 地址和凭据只放路由器本地节点模块。
- 更新正式部署文档，说明如何在本地 `TikTok-ISP-Local` 模块手动修改密码；公共仓库仅保留占位模板。
- 版本索引改为单一稳定方案，验证器覆盖 stable 状态、iKuuu 日本首跳合同、模块哈希、129 条规则、占位凭据、历史快照和本地链接。

## 仓库版本基线 — 2026-10-17

- 将 `tiktok-router-loongproxy-jp-us v1.0.0` 固定为唯一首个正式版本；此前的其他版本和 beta 版本从当前记录、Git 标签与 GitHub Releases 清理，Git 提交历史保留。
- 后续版本号必须严格递增，并在对应版本记录中写入具体更新内容。保留本正式版的 OpenClash 设置建议、专家角色和官方指南入口。
