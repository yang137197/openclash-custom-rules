# v1.0.13 部署、检查与回退

tiktok-router-loongproxy-jp-us · stable · 2026-12-15。使用一套完整云覆写和配对本地模块。保持原有订阅与美国出口凭据。无需安装服务、独立控制器或编辑系统脚本。

## 开始前

1. 在路由器本地备份当前能使用的两个模块、旧 URL、启用状态、匹配路径、顺序和原预约时间。已填写的模块与调试日志均含敏感信息，请勿公开。
2. 在「服务 → OpenClash → 配置管理」确认当前主配置来自 iKuuu，原始配置包含顶层 `proxies` 和 `dns.nameserver-policy` 下的 `+.后缀` TCP 解析策略。若原始订阅只剩节点或被转换工具删去 DNS，先保留旧配置。不要把订阅链接或私人 DNS 写入云模块。
3. 在「服务 → OpenClash → 运行状态 → 覆写模块」将唯一的完整云模块改为下方滚动地址并更新内容。需要锁定快照时选标签固定地址。不要同时启用旧云模块或手动重启尚未配对的模块。

**日常滚动覆写**

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf

**v1.0.13 标签固定覆写**

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/openclash-overwrite.conf

已使用 `0cbc423` 配对候选时，只需切换云模块地址，保留已填写的本地模块，更新后统一重启。正式版沿用通过测试的原始字节，云模块首行仍保留 `candidate` 注释。版本状态以 [GitHub Release](https://github.com/yang137197/openclash-custom-rules/releases/tag/tiktok-router-loongproxy-jp-us-v1.0.13) 与校验值为准。

## 修改现有本地模块

只需两处修改。已填的两个订阅 URL、ISP 参数、`proxy-providers:` 和 `proxies+:` 全部保留。若有额外自定义 DNS 或其他操作段，先核对差异，避免覆盖。

**第一处**　在 `[YAML]` 之后、`proxy-providers:` 之前，将原来的 `dns: {}`（v1.0.9 至 v1.0.11）或含手写 DNS 的整个 `<dns>`、`dns` 块（v1.0.12）替换为以下三行。不要重复添加 `[YAML]`。

```yaml
<dns>: {}
dns:
  proxy-server-nameserver-policy!: {}
```

**第二处**　在文件最末尾、`dialer-proxy: TikTok首跳` 下方另起一行，原样追加下面两行。复制整个代码块，`ruby_edit` 是一个完整的物理行。保留英文引号、反斜杠和 `$CONFIG_FILE`。本段不需要填写地址或密码。

```ini
[Overwrite]
ruby_edit "$CONFIG_FILE" "['dns']['proxy-server-nameserver-policy']" "(Value.dig('dns','nameserver-policy').is_a?(Hash) ? Value['dns']['nameserver-policy'] : {}).select { |k,v| k.is_a?(String) && k.match?('\A\+[.](?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?[.])+[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\z') && (v.is_a?(String) || (v.is_a?(Array) && !v.empty?)) && (v.is_a?(Array) ? v : [v]).all? { |u| u.is_a?(String) && u.match?('\Atcp://(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?[.])+[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?:[1-9][0-9]{0,4}\z') && u.split(':').last.to_i <= '65535'.to_i } && Value['proxies'].is_a?(Array) && Value['proxies'].any? { |p| p.is_a?(Hash) && p['name'] != 'TikTok-ISP-Local' && ('.' + p['server'].to_s.downcase).end_with?(k.split('+').last.downcase) } && Value['proxies'].none? { |p| p.is_a?(Hash) && p['name'] == 'TikTok-ISP-Local' && ('.' + p['server'].to_s.downcase).end_with?(k.split('+').last.downcase) } }"
```

本地模板先清理旧策略，再用上面的命令提取最新值。仅复制第一处会让节点策略保持为空。若需从头新建，使用同目录的 [local-tiktok-proxy.conf](local-tiktok-proxy.conf)，填入两条返回 Mihomo YAML 的订阅 URL、固定美国 SOCKS5 主机、整数端口、用户名和密码。字符串按 YAML 语法加引号，保留 `udp: false`、`dialer-proxy: TikTok首跳` 和全部筛选表达式。

## 更新频率与应用

- 打开「服务 → OpenClash → 配置订阅」。建议开启自动更新，更新模式「预约」，更新时间（每周）选「每天」，更新时间（每天）选「04:00」。确认 iKuuu 配置订阅已启用，点击「提交设置」。v0.48.002 预约会作用于所有启用的配置订阅。按路由器时钟运行，可改为其他业务低峰时间。
- 两个节点提供商每小时独立刷新。单独更新节点无法重算专用 DNS。完整订阅内容有变化并重新合并后才会刷新映射。两个周期之间可能不同步。若机场刚更换域名，可在允许短暂中断时手动更新完整配置并核对合并结果。
- 核对顺序为内置模块、完整云模块、本地模块。只启用一套完整云模块及其本地配对，两者匹配同一个配置路径。列表中云在上、本地在下。保存后统一重启 OpenClash。此操作会中断已有连接。仅重载防火墙无法重新合并。
- 详细行为及频率见[开发需求 A1–A6](REQUIREMENTS.md)。

## 实机检查

1. 在「配置管理」查看当前配置的原始与运行两栏。原始 `dns.nameserver-policy` 中匹配入口的 TCP DNS 应出现在运行配置 `dns.proxy-server-nameserver-policy` 下，字段名没有感叹号。运行配置仍应保留两个通用节点 DNS，普通 DNS 中 TikTok 和 Google 策略不变。若为空、仍有旧值或出现 `skip invalid Overwrite command`，停止验收并核对原始策略、模块版本与顺序。
2. 连续观察至少 10 分钟，记录日本、俄罗斯入口的解析结果、健康检查和真实连接。分开记录无地址、已有 IP 后 TCP 超时以及 204 检测失败。检查 TikTok 播放经日本首跳和原固定美国出口、Ozon/VK、良心云流媒体、普通默认代理、.cn 与手动直连。单独的 TikTok UDP REJECT 不能证明播放失败。
3. 次日核对计划任务时间和配置更新日志。若订阅未变化，可确认检查已执行，无法据此确认真实 DNS 轮换。若确有变化，核对新地址已继承且旧值消失。不要人为改坏实际订阅。查看「运行日志 → 调试日志 → 生成日志」，只分享脱敏记录、模块顺序、业务与回退结果。遮盖订阅、入口、DNS 地址、IP、ISP 及面板密钥。

## 回退

出现解析失败、代理或播放中断时，恢复备份的完整云 URL 和内容、原本地模块、顺序、路径与启用状态。若调整了预约，也恢复备份的时间和开关。统一重启 OpenClash 并复测原有业务。不要仅删除 `[Overwrite]` 而保留空的节点策略。

- 之前使用 v1.0.9 时，恢复该版本的本地模块和[上一正式版固定云覆写](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/openclash-overwrite.conf)。滚动地址会跟随当前正式版，无法锁定旧版。
- 之前使用 v1.0.11 时，恢复配对的 `dns: {}` 和 [v1.0.11 固定云覆写](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/971b6b8b64b68f894aff8c00a875ae213d1cce10/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.11/openclash-overwrite.conf)。
- 之前使用 v1.0.12 时，恢复已填静态映射和 [v1.0.12 固定云覆写](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/0eda1a8596dc5492ce60208695888a5225083d2e/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.12/openclash-overwrite.conf)。若原来使用其他版本，以自己的备份为准。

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

五组及提供商60秒/5秒/期望204/lazy:false。GLOBAL不定时检测。俄罗斯域名源每86400秒更新，经ikuuu-默认代理获取，首次下载须实机验证。不新增依赖、服务或核心升级。

2026-12-14 实机日志显示 OpenClash 0.48.002、alpha-gbc76c13、OpenWrt 24.10.2、x86_64、内核 6.12.38，Fake-IP、规则模式、禁用 QUIC 开启、IPv6 代理和 IPv6 DNS 关闭。已确认本版测试通过，详见[环境记录](ENVIRONMENT.json)。

[官方模块合并说明 §16.1、§16.2.2、§16.2.3](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/16-overwrite-module-format.md) · [DNS 设置 §11.3](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/11-overwrite-settings.md) · [日志 §13.2](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/13-logs.md)
