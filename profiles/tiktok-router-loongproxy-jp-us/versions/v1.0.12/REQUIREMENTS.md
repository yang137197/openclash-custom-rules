# tiktok-router-loongproxy-jp-us v1.0.12 需求合同

2026-12-14，candidate，待实机验证。承接 [v1.0.11](../v1.0.11/REQUIREMENTS.md)。本次仅更新 C5 中的本地模块和节点 DNS 约定，同时扩展 C6、C7 的验证范围。正式滚动仍为 v1.0.9。

## 背景和范围

旧运行配置中节点专用策略为空。iKuuu 订阅为特定入口后缀指定 TCP DNS，而云模块强制替换普通 DNS 策略并清空节点策略。故障样本包括无 IPv4 结果和解析成功后连接入口超时，二者可能有不同原因。不同客户端的节点完整域名和观测时间也不同。不能据此认定线路故障均由覆写引起。

- N1：保留云模块的 proxy-server-nameserver 和既有普通 DNS、直连 DNS、Google/TikTok 查询策略。只去掉云模块的 proxy-server-nameserver-policy!: {}，避免覆盖本地节点映射。
- N2：配对的本地模块在 [YAML] 内先合并空的 <dns> 映射，再在 dns 下以 proxy-server-nameserver-policy! 写入订阅指定的单一后缀和 TCP DNS。字段值只由用户在路由器本地填写。不得在公共模板、测试、文档或日志提交真实后缀、私有 DNS 地址或凭据。
- N3：该映射按代理服务器域名匹配，不按策略组名称匹配。使用该后缀的日本、俄罗斯等入口生效，其他节点沿用原节点解析器。专用 DNS 自身主机名须能引导解析。专用 DNS 不可达可能导致匹配节点失败，不承诺回退公共 DNS，不静态固定入口 IP。
- N4：保留五个显式策略组和 GLOBAL、订阅隔离、既定 fallback 顺序、60 秒/5000 毫秒/204/lazy:false。保留 TikTok 日本首跳及固定美国 ISP、UDP 保护与紧邻 REJECT，.cn、俄罗斯、良心云、默认代理及手动直连的规则和顺序均不变。保留原 UCI、运行模式、IPv6、TUN、QUIC，无额外服务。
- N5：用官方合并逻辑验证缺少 DNS 段和已有策略两种输入，复现旧版覆盖并验证新映射。用真实 Mihomo 核心与回环 DNS 验证日本和俄罗斯入口、专用解析器域名引导、相似后缀隔离及原分流。手动源照常维护，不限制条数、顺序或重复项。
- N6：用户在实机检查合并结果、实际解析路径、连续多轮健康检测和真实连接，分别报告代理、TikTok 播放、俄罗斯、流媒体、.cn、手动直连和配对回退。仅有测速通过或一次可用不代表间歇故障已消除。收到本候选对应的脱敏调试日志、模块顺序及用户验收前保持 candidate。

## 依据

- [OpenClash 16-overwrite-module-format.md §16.1、§16.2.3](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/16-overwrite-module-format.md) 说明合并顺序及强制覆盖。
- [Mihomo DNS](https://wiki.metacubex.one/config/dns/) 和 [目标版本解析器](https://github.com/MetaCubeX/mihomo/blob/bc76c1398c6e70089367a30169d0df7c7f77c42d/dns/resolver.go#L570) 说明代理节点使用单独的解析策略。
- 既有规则来源见 [v1.0.10](../v1.0.10/RULE_SOURCES.json)。
