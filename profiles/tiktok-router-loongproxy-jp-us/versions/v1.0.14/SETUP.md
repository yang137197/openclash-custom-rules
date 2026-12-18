# v1.0.14 换源、验证与回退

tiktok-router-loongproxy-jp-us · candidate · 2026-12-17。仅在升级到本候选云覆写后才能单改 URL。当前正式滚动地址仍为 v1.0.13，直接替换其机场地址可能筛掉所有节点。

## 首次从 v1.0.13 升级

1. 在路由器本地备份现有云模块的地址与内容、已填本地模块、启用状态、配置路径和顺序。保管好原第二订阅地址。不要上传本地模块或分享订阅令牌。
2. 复制下方[固定云覆写订阅地址](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/580622ae99651409d1a6ce83b2fd385921da0712/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.14/openclash-overwrite.conf)。它锁定已通过本地验证的提交 `580622a`，不跟随分支变更。[完整云覆写文件](openclash-overwrite.conf)的 SHA-256 为 `34c4fa224c939b7011d58267eb0191cb6ccdb598d47282beb4865e0072a83350`。

   ```text
   https://raw.githubusercontent.com/yang137197/openclash-custom-rules/580622ae99651409d1a6ce83b2fd385921da0712/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.14/openclash-overwrite.conf
   ```

3. 在「服务 → OpenClash → 运行状态 → 覆写模块」将原完整云模块切到本候选的远程地址，更新内容。继续使用原来已填好的 [v1.0.13 配对本地模块](../v1.0.13/local-tiktok-proxy.conf)，不要用空模板覆盖。顺序从上至下为内置、完整云覆写、配对本地模块，仅启用后两项且匹配同一配置。保持 iKuuu 完整主配置和原 ISP。
4. 保存并重启 OpenClash，现有连接会中断。先核对「流媒体与下载」组出现 `MEDIA: ` 节点。若仍显示旧组名，先检查云模块内容、路径及顺序，暂缓更换订阅。首次升级也会将原第二订阅中的非日本节点纳入检测。

## 以后只换一处

在同一页面编辑已启用的**本地模块**，找到 `[YAML]` 中的 `proxy-providers → dual-liangxinyun → url`。只替换原 `url` 的值并保留缩进。以下为定位示例，地址为虚构值，不能直接使用或替换整个模块。

```yaml
proxy-providers:
  dual-liangxinyun:
    url: 'https://media.example.invalid/subscription?token=EXAMPLE'
```

- 旧键名仅用于兼容现有本地模块。保留 `filter`、`path`、`override` 等原字段，云模块合并时自动移除旧过滤条件和固定缓存路径，设置显示前缀。保持 `dual-ikuuu`、完整主订阅、美国 SOCKS5 和 `[Overwrite]` 不变。
- 推荐选用路由器可通过 DIRECT 访问、包含顶层 `proxies` 的 Mihomo/Clash YAML 订阅，节点名称唯一，协议须为当前内核支持。无需改名或另选国家。若新机场依赖自己的 DNS、认证头或转换服务，单个 URL 未必足够。仅使用可信来源。
- 保存并重启 OpenClash 使本地修改重新合并。只点提供商刷新无法应用新 URL。相同 URL 的内容更新可等提供商刷新，换回历史 URL 可能先读该地址的缓存。无需每次重新发布或更新云模块。
- 原日本专线流媒体和高速 CUCM 命名按原编号优先，其他名称按订阅顺序故障转移。各地区都可能成为出口，流量说明等伪节点也可能进入组。全部节点会参与检测，请留意订阅规模、倍率和流量。测速不代表实际带宽。

## 实机验收

1. 查看「配置管理」中的运行配置。确认 `dual-liangxinyun` 对应新地址，无原日本专用过滤器和固定缓存文件，节点前缀为 `MEDIA: `。在面板核对该组包含各地区实际可加载的节点。若组空、只剩 REJECT、仍是旧机场或启动失败，停止测试并恢复。
2. 对比同一视频与同一下载资源，核对连接日志命中「流媒体与下载」。记录实际播放与下载表现。核对原美国出口的 TikTok 播放、普通代理、俄罗斯、.cn 与手动直连。核对原 iKuuu 节点 DNS 仍已继承，不以单次 204 代替业务结果。
3. 只换回原第二 URL 并重启，确认组成员和流量恢复。记录当前插件及内核版本、模块顺序、业务结果与本次脱敏调试日志日期。隐去订阅、凭据、入口和面板密钥。环境资料见[环境记录](ENVIRONMENT.json)。

## 回退

- **只回退机场**　使用候选云模块时还原原第二 URL，保存并重启。此时仍纳入原订阅全部节点。
- **完整回退**　恢复升级前备份的两个模块及原地址、配置路径、顺序和启用状态，统一重启。若须锁定旧版本，用 [v1.0.13 固定云覆写](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/openclash-overwrite.conf) 搭配原 v1.0.13 本地模块和原良心云 URL。固定快照不含之后的手动直连更改，优先使用备份。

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

用户确认目标仍为 OpenClash 0.48.002、Mihomo alpha-gbc76c13、OpenWrt 24.10.2 x86_64。历史环境详见 [v1.0.13 记录](../v1.0.13/ENVIRONMENT.json)，本版尚待实机验证。

[官方覆写模块说明 `16.1、`16.2](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/16-overwrite-module-format.md) · [配置订阅](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/12-subscribe-config.md) · [Mihomo 代理集合](https://wiki.metacubex.one/config/proxy-providers/) · [需求与边界](REQUIREMENTS.md)
