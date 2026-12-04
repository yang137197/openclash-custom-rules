# tiktok-router-loongproxy-jp-us v1.0.9 正式版应用与回退

状态：**stable**。用户于2026-12-04确认验收并授权发布，同日10:16:59调试日志和模块顺序截图已核对；运行文件与所测2c2d856原字节相同。两个iKuuu组为顺序fallback，良心云、固定美国出口、分流、直连与本地模板不变。

## 行为与限制

三个多节点业务组按顺序选择第一个检测可用节点，不因后序节点变快而改选；前序节点恢复后会自动回切，即使备用节点仍健康。这不是永不自动切换，也不筛选近期稳定性或最低延迟。偶发超时仍可能触发切换/回切，无额外恢复观察期。不要在面板手动固定自动组节点。

iKuuu 两组沿用过滤后的订阅顺序；良心云保持专线01–99在前、高速01–99在后。固定美国 ISP 只有原节点，故障时不转普通机场或 DIRECT。GLOBAL 手动且不定时检测。已有 TCP 连接不保证在故障转移时无缝迁移。

## 当前最有价值的下一步

先备份当前可用完整云模块的内容、远程 URL、启用状态、配置匹配路径和排序；本地配对模块保留私有副本。保存于自己电脑，不发送凭据。入口为 OpenClash 运行状态页顶部“覆写模块”。没有可恢复的一套模块时，不应用候选。

## 手动应用正式版

1. 完整云覆写使用本文末尾原main滚动远程地址；需要锁定快照时使用本版标签固定地址。已验收候选的用户只将原固定候选URL改回main地址，点击更新并重启；先确认一套可回退模块已保存。
2. 现有已验收 v1.0.8 本地模块与本版本模板逐字节相同，可继续使用；不重新填写订阅或 ISP 参数，不增加新的本地 ISP 节点副本。新用户只在私有模板中填写两条 Mihomo YAML 订阅与 Loongproxy 参数。
3. 候选云模块和现有本地模块匹配同一配置完整路径；云位于本地上方。关闭原完整云模块及其他历史测试云模块，启用候选云模块，保留一套配对本地模块。所有调整完成后统一重启 OpenClash。
4. 检查四组：TikTok首跳、良心云-日本专线流媒体、ikuuu-默认代理 为 fallback；Tiktok美国出口测速 为 select，仅一个 TikTok-ISP-Local；GLOBAL不新增定时检测。不以面板标签“自动选择”替代实际类型判断。
5. 先确认普通代理与直连，再确认 TikTok 打开和播放、流媒体分流、面板关闭后仍有新检测。节点缺失、解析失败或业务断连即完整回退，保存日志，不连续改开关试错。
6. 按本版 REQUIREMENTS.md 验证故障与恢复；只能由用户在可控条件下操作，不对真实路由器自动注入故障。故障/恢复未测则明确标记未验证。

## 本地占位模板

两个订阅须返回含 `proxies` 列表的 Mihomo YAML，不能用 Base64 URI 订阅。填写对应 FILL_ME_IKUUU_SUBSCRIPTION_URL、FILL_ME_LIANGXINYUN_SUBSCRIPTION_URL、FILL_ME_PROXY_HOST、FILL_ME_PROXY_PORT（整数）、FILL_ME_USERNAME、FILL_ME_PASSWORD。完整 URL 使用 YAML 单引号，内部单引号写成两个单引号。

保留 TikTok-ISP-Local、socks5、udp:false、dialer-proxy: TikTok首跳；IK:/LXY: 前缀和提供商筛选保持。订阅下载仍为 DIRECT、3600秒更新，需实机确认路由器可拉取；本候选不安装依赖或订阅转换服务。真实值仅保存在用户本地。

## OpenClash 设置建议


本模块不写 UCI。已有设置保持实际基线；下表供新安装或恢复默认后核对，不要求因本次发布随意改变现有开关。路径均在“服务→OpenClash”下，来源为官方指南08/09/10/11对应设置章节及原正式版设置基线；2026-11-26的v1.0.8日志可见禁用QUIC停用，该偏差只作为历史参考。

| 页面 | 设置 | 建议与适用条件 |
|---|---|---|
| 插件设置→模式设置 | 运行模式/代理模式 | 原基线 Fake-IP增强、规则模式；不借本候选改TUN/混合模式 |
| 同上 | UDP转发 | 沿用现状；ISP节点udp:false保持 |
| 同上 | 旁路网关兼容 | 主路由/回程正常建议关闭，仅依据回程证据调整 |
| 插件设置→流量控制 | 路由器本机代理 | 原正式版建议开启；订阅的显式DIRECT下载需独立验证 |
| 同上 | 绕过指定区域IPv4 | 原基线绕过中国大陆，数据源MetaCubeX cn.mrs；候选不改 |
| 同上 | 禁用QUIC | 原正式版建议开启，但实际值以当前设备记录为准；候选不改 |
| 同上 | 绕过服务器地址/仅允许内网访问 | 建议开启，沿用基线 |
| 同上 | 仅允许常用端口 | 建议关闭，沿用基线 |
| 插件设置→IPv6设置 | IPv6代理/DNS/区域绕过 | 原基线关闭；不宣称全网IPv6已关闭 |
| 插件设置→DNS设置 | 本地DNS劫持 | 原基线Dnsmasq转发；客户端需使用路由器DNS |
| 覆写设置→DNS设置 | 自定义上游DNS/遵守路由规则/Fake-IP持久化 | 原基线开启，候选沿用解析器结构 |
| 同上 | 附加上游/追加默认DNS/Fallback | 原基线关闭，由完整云模块管理 |
| 同上 | 自定义Fake-IP-Filter | 原基线开启、rule模式，保留TikTok/Google优先Fake-IP |
| 覆写设置→Meta设置 | 嗅探/纯IP嗅探/进程查找 | 原基线前两项开启、进程查找off；不改变 |
| 覆写设置→规则设置 | 仅代理命中规则/额外本地规则 | 原基线关闭；额外规则若存在需核对优先级 |
| 插件设置→GEO数据库/大陆白名单订阅 | GeoSite、GeoIP、CN provider | 保持可用；TikTok、private、google、CN及Telegram分类依赖有效数据 |

四组与提供商仍每60秒检测、5秒超时、期望204、lazy:false；GLOBAL不检测，不依赖面板打开。本候选不写UCI、不安装服务、不修改DNS/IPv6/TUN/QUIC开关。

设置建议沿用原基线，但本版实际状态以2026-12-04日志为准：fake-ip/rule、禁用QUIC启用；IPv6代理/Mix混合与区域绕过启用，与原建议关闭存在偏差，核心和DNS ipv6仍false；TUN enable:true、stack:system。本版不修改这些开关，ENVIRONMENT.json已记录偏差，不能将核心ipv6:false说成全网IPv6关闭。

## 完整回退

1. 关闭候选完整云模块，恢复备份的 v1.0.8 完整云模块、原远程 URL、匹配路径和顺序；本地配对模块保持原已填值。
2. 确认仅启用原完整云模块和一套配对本地模块，再统一重启 OpenClash。
3. 确认普通代理、TikTok及直连恢复。不能只关闭云模块而留下无法配对的本地节点引用；无需停止或卸载控制器/服务。

如果回退后仍失败，先提供新生成且脱敏的调试日志，暂停反复尝试其他配置。

## 实机证据与日常更新

已核对2026-12-04 10:16:59日志及模块顺序截图，用户已确认v1.0.9验收。日志采样没有TikTok流量，业务通过来自用户确认；不能把合成测速或日志采样当作全部场景播放证明，详见ENVIRONMENT.json与VALIDATION.md。

以后若发生配置差异或故障，通过OpenClash“运行日志 → 调试日志 → 生成日志”取得当时日志，遮盖订阅、全部代理/ISP认证及面板密钥后分析；原始日志不入仓。本版运行配置已验收，不因发布自动更改路由器开关。

正式滚动继续沿用原地址，发布时同步本版内容；日常手动直连维护经工作流成功后再更新并重启：

```text
https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf
```

本版标签固定覆写，不随日常规则更新：

```text
https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/openclash-overwrite.conf
```

唯一Release本地.conf模板与v1.0.8相同，现有已填写的本地模块继续使用。不要混用只有“日本-入口”引用的v1.0.7完整云模块。
