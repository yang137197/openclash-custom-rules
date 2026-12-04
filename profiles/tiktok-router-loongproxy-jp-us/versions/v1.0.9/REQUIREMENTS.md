# tiktok-router-loongproxy-jp-us v1.0.9 需求合同

状态：**stable**。用户于2026-12-04确认验收并授权发布；同日10:16:59调试日志与模块顺序截图已核对。2026-12-03 用户要求自动测速、故障转移，并明确选择“保留无控制器约束，接受原生按顺序故障回退，无法保证近期稳定且最低延迟”；GLOBAL 与固定美国 ISP 保持原边界。此选择取代最初的历史稳定性筛选要求，不能把原生 fallback 描述成已实现该筛选。

本版本沿现有方案从 v1.0.8 递增，正式发布将已验收模块同步原main滚动入口；旧已发布快照不变。继承的 D1–D13 在此完整列出；F1–F4 记录本次变更与验收。

- D1：`TikTok首跳` 只使用 `dual-ikuuu` 中“日本Z＋数字＋IEPL”节点，保留原名称筛选，容忍旗帜、前缀、空格与倍率后缀，不锁定节点数量。选择类型由 url-test 改为单层 fallback，移除 tolerance。优先级沿用过滤后的提供商节点顺序；不新增 Z 编号排序，订阅重排可能改变优先级。
- D2：`Tiktok美国出口测速` 仍为 select，仅引用精确节点 `TikTok-ISP-Local`，SOCKS5、udp:false、dialer-proxy: TikTok首跳 及原 ISP 参数均不变。只检测完整链路，不增加备用美国出口。
- D3：TikTok 仍经 iKuuu 日本首跳 → Loongproxy 美国 ISP，保留紧邻的 TikTok REJECT 保护，不回退普通机场、良心云或 DIRECT。空组 empty-fallback:REJECT；所有实际节点检测失败时，原生 fallback 仍可能报告首个不可用节点，不宣称面板必然显示 REJECT。
- D4：`良心云-日本专线流媒体` 仍只引用 `dual-liangxinyun`；允许日本专线xx|BGP|流媒体、日本高速xx|BGP|CUCM，名称兼容与允许范围不变。
- D5：良心云单层 fallback 与排序完全不变：专线01→…→99，然后高速01→…→99，缺号跳过，同号别名沿提供商原顺序。00、100 或不符合类别/协议标签的名称不自动加入；新增允许编号无需逐一维护。
- D6：三个多节点业务组均使用原生顺序 fallback；不因另一个节点延迟更低而改选，但前序节点恢复可达后会自动回切，即使当前备用节点仍健康。故障和恢复依据核心的检测状态，不增加连续失败阈值、恢复观察期、成功率、延迟方差或历史窗口。偶发检测失败仍可能造成切换和回切，不承诺消除抖动。
- D7：`ikuuu-默认代理` 仅用与首跳相同的 iKuuu 节点筛选，改为单层 fallback 并移除 tolerance，优先级为过滤后的提供商顺序。Google、AI/Claude、GitHub网页/API、邮件、电商、新闻和普通境外代理仍走此组。两组独立，不要求状态始终相同。
- D8：四个业务组与两个提供商均保留 https://www.gstatic.com/generate_204、60秒、5000毫秒、期望204、lazy:false。固定 ISP 测完整链路，首跳测节点本身；204 不证明带宽、解锁或视频播放。GLOBAL 仍由内核生成，手动选择，不定时检测；不修改面板。
- D9：指定流媒体和下载分类不变：YouTube、Netflix、Telegram、Disney+、HBO/Max、Prime Video、Twitch、Spotify、Apple TV+、Steam、Epic、Blizzard、MEGA、Dropbox，以及 objects.githubusercontent.com、release-assets.githubusercontent.com 走良心云。平台整站分类，无法按 HTTPS 路径或文件大小拆分；Google Drive/OneDrive 不整站迁移。
- D10：路由顺序、DNS 结构/解析器和插件开关不变：私网/局域网 DIRECT → TikTok ISP及紧邻REJECT → 指定流媒体/下载（排除手动直连、CN域名及已解析CN IP）→ Google默认代理 → Manual-Direct → CN域名/IP DIRECT → iKuuu默认MATCH。Telegram IP补充不变；不改防火墙、IPv6、TUN、QUIC或UCI。
- D11：`rules/manual-direct.yaml` 保持原字节。本候选生成时完整复制当前源的内容、顺序和重复项；不固定域名清单、条数或源哈希。日常维护流程 A 与正式版本流程 B 保持，正式发布同步原main滚动模块，日常直连按永久流程A生成。
- D12：机场提供商隔离、IK:/LXY: 前缀及本地模板不变；不通过 include-all 混选机场。两订阅须返回含 proxies 列表的 Mihomo YAML。真实订阅、ISP地址/端口/账号/密码与面板密钥仅保存在用户本地，不入 Git/GitHub。
- D13：仅用 [YAML] 覆写，不引入控制器、服务、定时任务、新依赖或核心更换。用户手动实机验证，开发者不操作路由器。正式发布仍须本候选日志、业务验收与回退通过；验收前不发布 stable、不更新正式滚动入口。
- F1：只有 TikTok首跳、ikuuu-默认代理 的 type 与 tolerance 删除属于运行差异；其他组、节点筛选、提供商、本地模板、DNS、规则与检测参数须通过范围校验。
- F2：真实核心的本地合成测试须证明：前序节点健康时，即使后序节点更快也不改选；前序节点失败后选择下一可用节点；前序恢复后回切。恢复回切是接受的原生限制，不测试为“永不自动切换”。
- F3：TikTok 首跳故障转移后，完整检测仍经固定 ISP；不得借故障转移绕过 ISP。验证分流、两订阅隔离、直连和缺失节点保护，停止假设现有连接可无缝迁移。
- F4：当前正式版为 v1.0.9，v1.0.8历史快照保持。本版本的桌面核心合成结果与目标设备实机验收分别记录；本版实机依据为2026-12-04日志和用户验收，旧版环境资料只作历史参考。

## 实机验收

1. 四个显式组与内核 GLOBAL；三个多节点组为 fallback，固定美国出口为仅1个ISP的select；来源、节点范围与名称不变。
2. 面板关闭后仍有新的自动检测记录；正常情况下不因后序节点变快而改选。不要在面板手动固定自动组节点，人工固定可能影响原生行为。
3. 在用户可控条件下验证故障向后与恢复回切；若不便安全制造故障，则将此实机项目明确标为未验证，不能用截图推断通过。不提供故障注入到业务路由器的自动脚本。
4. TikTok 打开并持续播放；完整链仍含原美国 ISP。普通网页/AI、指定流媒体/下载、国内、局域网与手动直连正常。
5. 停用候选、恢复原配对云模块及原顺序并统一重启，确认 v1.0.8 业务恢复。本地模板逐字节相同，无需改 ISP 凭据。
6. 生成本候选对应的 OpenClash 调试日志，脱敏后提供，并分别说明业务、故障/恢复及完整回退结果。

## 实现依据和限制

- [OpenClash 用户指南](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/SKILL.md)，及 [16-overwrite-module-format.md](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/16-overwrite-module-format.md) §16.1、§16.2。
- [Mihomo fallback 文档](https://wiki.metacubex.one/config/proxy-groups/fallback/)与[历史实机核心对应的 findAliveProxy 源码](https://github.com/MetaCubeX/mihomo/blob/bc76c1398c6e70089367a30169d0df7c7f77c42d/adapter/outboundgroup/fallback.go)：未人工固定时遍历节点，返回顺序中第一个 AliveForTestUrl 为真的节点。
- [url-test 文档](https://wiki.metacubex.one/config/proxy-groups/url-test/)中的 tolerance 为切换容差，不是历史稳定性过滤。此候选不承诺最低延迟、不统计近期稳定性、不提供防抖隔离期；单次健康检测恢复可能立即重新获得优先级。

## 2026-12-04 实机证据与正式发布

用户明确确认“v1.0.9已验收，发布正式版”，随后提供本版10:16:59生成的调试日志和模块列表截图。已验收云与本地模板和2c2d856固定提交逐字节相同；本次只补充证据和发布记录，不改运行文件。

插件0.48.002、alpha-gbc76c13、OpenWrt24.10.2/x86_64、N6005/4C4T、内核6.12.38。四组定义和规则提供商与候选逐项一致，148条手动直连同序含重复项一致；37条规则中9条IP规则受日志脱敏影响，不能独立恢复遮蔽地址。DNS非掩码字段一致、掩码与候选兼容。模块段为空，由用户截图及用户文字确认内建脚本置顶、云在本地上方且两者启用，无其他启用模块；截断的文件名仅记录可见前缀。

IPv6代理/Mix混合实际启用与原建议关闭存在偏差；核心与DNS ipv6仍false，TUN system启用，禁用QUIC启用，本次不改开关。采样有普通代理和良心云流量，无TikTok采样；播放、故障/恢复及回退通过来自用户整体验收，不能声称日志独立覆盖。原始日志、截图和凭据不入仓。
