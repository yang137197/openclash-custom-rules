# tiktok-router-loongproxy-jp-us v1.0.12 候选应用与回退

本候选仅供手动测试。相对 v1.0.11，需要同时更新一套完整云模块和配对的本地模块。单独更换云 URL 不会自动从机场订阅中提取专用 DNS。正式滚动仍为 v1.0.9。

## 从 v1.0.11 升级

1. 在路由器私下备份当前可用的完整云内容、固定 URL、已填本地模块、匹配路径和排序。记录原节点组及故障表现。不要发送已填模板或私人地址。
2. 在 Windows 正常使用的 iKuuu 订阅配置中，找到 `dns.nameserver-policy` 下匹配 iKuuu 节点服务器域名的那一行。复制完整的后缀键和 `tcp://` 值，保留开头的 `+.`、全部主机名和端口。若订阅已不提供该条目，先核对新订阅，不猜测地址。
3. 在 OpenClash 运行状态页的“覆写模块”中编辑原配对本地模块。只把 `[YAML]` 下的 `dns: {}` 替换成下方四行。示例最后一行必须整行换成第 2 步的私有映射，缩进四个空格。保留已填的两条订阅、ISP 和其余内容。若已有自定义 DNS 设置，先核对差异，不能直接覆盖或重复添加 dns 键。

```yaml
<dns>: {}
dns:
  proxy-server-nameserver-policy!:
    '+.nodes.example.invalid': 'tcp://resolver.example.invalid:8080'
```

上例完全虚构，不能直接上线。`<dns>: {}` 和 `dns:` 都要保留，并按此顺序排列。官方合并器将两者解释为同一字段。前者补齐缺失的父映射，后者的 `!` 确保替换旧的节点解析策略。若少了前者，原配置缺少 dns 段时，合并器可能把感叹号作为字段名保留下来。不要改写普通 `nameserver-policy`，不要把入口 IP 当作 DNS 服务器。

4. 在同一页面把唯一完整远程云模块更新到本候选的固定提交 URL。云模块在本地模块上方，两者匹配同一配置完整路径。不要叠加旧云或另一份本地模板。保存两项并统一重启 OpenClash，使覆写重新合并。只重载防火墙不会生效。
5. 如需从头填写，使用本目录 [local-tiktok-proxy.conf](local-tiktok-proxy.conf)。用第 2 步的真实映射替换两个 DNS 占位字段。其余字段分别填写两个返回 Mihomo YAML 的订阅 URL、固定美国 SOCKS5 主机、整数端口、用户名与密码。保留 udp:false、dialer-proxy: TikTok首跳、提供商前缀和匹配规则。只把填好的模板保存在路由器本地，不上传 GitHub。

## 实机验证

- 在合并后的配置中确认 `dns.proxy-server-nameserver-policy` 只有指定后缀，字段名已经没有 `!`。保留两项公共节点解析器、普通 DNS 策略和直连 DNS。查验时遮盖私人地址。实际查询须能完成专用 DNS 主机引导解析及 TCP 连接。
- 关闭面板观察多轮自动检测，建议连续 10 分钟。对比相同节点的新连接、空解析、入口 TCP 超时及 204 失败，记录时间和节点编号。匹配后缀的入口应由专用解析器处理，非匹配节点沿用原解析器。若只看到缓存或看不到查询，标记未核实。若仍有超时，区分 DNS 失败与已获得 IP 后的 TCP 超时。
- 检查日本首跳和默认组、TikTok 经日本到原美国 ISP 的实际播放、俄罗斯组及 Ozon/VK、良心云媒体、普通代理、手动直连及 .cn 新连接命中 DomainRegex 后 DIRECT。检测成功无法证明平台解锁或播放。出现影响业务的故障立即配对回退。
- 按“运行日志 → 调试日志 → 生成日志”保留本版记录。分享前检查专用 DNS、入口域名、IP、订阅、ISP、面板密钥是否均已遮盖。另报启用模块顺序、实际业务与回退结果。日志未包含的项目不当作已通过。

## 完整回退

恢复备份的两个原模块（包括本地原 `dns: {}`）、原 URL、匹配路径、启用状态和顺序，然后统一重启。核对策略组、普通代理、TikTok 播放、良心云、俄罗斯和直连。若原版为 v1.0.11，固定云地址如下。回退只恢复原配置，不保证旧故障消失。

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/971b6b8b64b68f894aff8c00a875ae213d1cce10/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.11/openclash-overwrite.conf

## OpenClash 设置建议

保留原正式版建议。不写UCI，不改现有稳定开关；下表供新安装或恢复默认核对，路径在“服务→OpenClash”下，依据官方指南08/09/10/11和原正式版基线。

| 页面 | 设置 | 建议与条件 |
|---|---|---|
| 插件设置→模式设置 | 运行/代理模式 | 原基线Fake-IP增强、规则模式；本候选不改已有TUN/混合模式 |
| 同上 | UDP转发 | 沿用实际值；ISP udp:false不变 |
| 同上 | 旁路网关兼容 | 主路由/回程正常建议关闭，只按回程证据调整 |
| 插件设置→流量控制 | 路由器本机代理 | 原建议开启；显式DIRECT拉订阅需单独验证 |
| 同上 | 绕过指定区域IPv4 | 原基线大陆，数据源MetaCubeX cn.mrs；不改 |
| 同上 | 禁用QUIC | 原建议开启；沿用实际值 |
| 同上 | 绕过服务器地址/仅允许内网访问 | 原建议开启；沿用基线 |
| 同上 | 仅允许常用端口 | 原建议关闭；沿用基线 |
| 插件设置→IPv6设置 | IPv6代理/DNS/区域绕过 | 原建议关闭；不因候选改现状，不宣称全网IPv6关闭 |
| 插件设置→DNS设置 | 本地DNS劫持 | 原基线Dnsmasq转发；客户端使用路由器DNS |
| 覆写设置→DNS设置 | 自定义上游/遵守路由规则/Fake-IP持久化 | 原基线开启；普通及直连解析器不变，入口后缀由本地模块提供 |
| 同上 | 附加上游/追加默认DNS/Fallback | 原基线关闭，由完整云模块管理 |
| 同上 | 自定义Fake-IP-Filter | 原基线开启、rule模式，保留TikTok/Google优先Fake-IP |
| 覆写设置→Meta设置 | 嗅探/纯IP嗅探/进程查找 | 原基线前两项开启、进程查找off |
| 覆写设置→规则设置 | 仅代理命中规则/额外本地规则 | 原基线关闭；已有额外规则需核对优先级 |
| 插件设置→GEO数据库/大陆白名单订阅 | GeoSite/GeoIP/CN provider | 保持可用；保留private/tiktok/google/CN和Telegram依赖 |

五组及提供商60秒/5秒/期望204/lazy:false；GLOBAL不定时检测。俄罗斯域名源每86400秒更新，经ikuuu-默认代理获取，首次下载须实机验证。不新增依赖、服务或核心升级。

2026-12-14 目标设备参考为上一候选的日志，OpenClash 0.48.002、alpha-gbc76c13、OpenWrt 24.10.2、x86_64、内核 6.12.38，Fake-IP、规则模式、禁用 QUIC 开启、IPv6 代理和 DNS 关闭。v1.0.12 尚未在该设备验证。

[官方模块合并说明 §16.1、§16.2.3](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/16-overwrite-module-format.md) · [DNS 设置 §11.3](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/11-overwrite-settings.md) · [日志 §13.2](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/13-logs.md)
