# tiktok-router-loongproxy-jp-us v1.0.9

**stable**。用户于2026-12-04确认v1.0.9验收并授权正式发布；同日10:16:59调试日志和模块顺序截图已核对。已验收运行文件原字节不变，正式发布同步原main滚动覆写入口。

## 本版需求与变化

本版在v1.0.8之上迭代，用户选择保留无控制器约束，接受原生按顺序故障回退，不要求实现近期稳定性筛选与最低延迟排序。

| 策略组 | 允许节点及选择方式 |
|---|---|
| TikTok首跳 | 仅dual-ikuuu的日本Z数字IEPL节点，由url-test改为单层fallback；沿过滤后的提供商顺序选择第一个检测可用节点 |
| Tiktok美国出口测速 | 保持select，仅TikTok-ISP-Local；原Loongproxy美国SOCKS5、udp:false、dialer-proxy: TikTok首跳不变 |
| 良心云-日本专线流媒体 | 保持单层fallback；日本专线01–99在前、日本高速01–99在后，缺号跳过 |
| ikuuu-默认代理 | 仅dual-ikuuu的日本Z数字IEPL，由url-test改为单层fallback；优先级沿过滤后的提供商顺序 |
| GLOBAL | 保持内核默认手动选择，不定时检测 |

仅两个iKuuu组的type改变并移除tolerance；四组及两个提供商仍60秒检测、5000毫秒超时、期望HTTP204、lazy:false，不依赖面板打开。节点筛选、机场隔离、IK:/LXY:前缀、原本地模板、DNS、分流及手动直连源保持。

不会因后序节点测得更低延迟而改选；**前序节点恢复后仍会回切，即使当前备用节点健康**。不统计历史成功率或延迟波动，不保证最低延迟、不提供额外恢复隔离期，偶发超时仍可能产生切换和回切。订阅重排可能改变iKuuu优先级；良心云编号顺序不随订阅乱序变化。

不安装控制器、常驻服务、定时任务或依赖，不更换核心，不定制面板，不自动修改UCI/插件开关；已建立TCP连接不保证无缝迁移。

## 流量路径和不变边界

- TikTok：iKuuu日本首跳 → 原Loongproxy美国ISP；保留紧邻TikTok REJECT、udp:false，不回退普通机场、良心云或DIRECT。
- 良心云：YouTube、Netflix、Telegram、Disney+、HBO/Max、Prime Video、Twitch、Spotify、Apple TV+、Steam、Epic、Blizzard、MEGA、Dropbox及objects.githubusercontent.com、release-assets.githubusercontent.com。
- iKuuu默认：Google、AI/Claude、GitHub网页/API/普通raw内容、邮件、电商、新闻及其余普通境外代理。
- DIRECT：私网、局域网、国内和手动直连。流媒体分类继续排除Manual-Direct、CN域名及已解析CN IP，路由顺序不变。

手动直连唯一源仍为rules/manual-direct.yaml，允许按需维护合法DOMAIN/DOMAIN-SUFFIX，保留重复项；不固定域名清单、数量或源哈希。永久流程A/B不变，旧正式快照、标签和Release不改写。

## 环境与验收

- 用户验收及发布授权：2026-12-04，用户明确确认本候选已验收。
- 用户测试来源：固定提交2c2d85603ac8604981969bb9f58134bb52c3ee91；云模块、本地模板与本版本对应文件逐字节相同，发布准备未改运行内容。
- 本地证据：60项Python回归、候选41项及v1.0.8基线36项原生合成场景通过，详见VALIDATION.md/JSON。首轮并行夹具失败和后续复测记录保留，根因未证实，不宣称修复了生产核心缺陷。
- 本轮日志：2026-12-04 10:16:59；OpenClash0.48.002、alpha-gbc76c13、OpenWrt24.10.2 r7492-3fda82b52、x86_64/N6005 4C4T、内核6.12.38。截图补证云在本地上方且均启用，内建脚本置顶；名称截断，仅记录可见前缀；用户另以文字确认仅云覆写和本地模块启用，无其他启用模块。GitHub CI已通过60项Python回归、Linux候选41项及基线36项原生场景，详见验证记录。
- ENVIRONMENT.json已verified：四组定义、规则提供商和148条手动直连一致；37条规则仅9条IP规则受脱敏影响，其余28条相同；DNS结构和非掩码字段一致、掩码与候选兼容。日志采样有普通代理和良心云流量、无TikTok采样；播放和故障/恢复/回退通过来自用户确认，不把采样当独立证明。原始日志、截图、私有配置和凭据不入仓。

## 日常滚动覆写地址

长期地址不变，正式发布同步为本版内容：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf

## 本版标签固定覆写地址


https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/openclash-overwrite.conf

云模块SHA-256：`656fb13859f276b4fef51ad09b8327e3fc256ccdbfbddc97b51c056f222a3519`

当前可用测试地址仍为固定候选提交：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/2c2d85603ac8604981969bb9f58134bb52c3ee91/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/openclash-overwrite.conf

## 唯一本地模板附件

正式Release只附一个与版本模板逐字节相同的local-tiktok-proxy.conf；不附填好凭据的配置、额外注释模板或独立填写指南。GitHub自动源码归档不能代替此附件。

附件下载地址：

https://github.com/yang137197/openclash-custom-rules/releases/download/tiktok-router-loongproxy-jp-us-v1.0.9/local-tiktok-proxy.conf

附件SHA-256：`0860797f702ba8189e07324ba06b5fc956594199abdf36e0cd9e4f90deacedb0`

已填好的v1.0.8配对本地模块可继续使用，模板原字节未变，不必重填订阅或ISP参数。

| 占位字段 | 信息及格式 |
|---|---|
| FILL_ME_IKUUU_SUBSCRIPTION_URL | iKuuu的Mihomo/Clash YAML订阅，须有proxies列表，完整URL用YAML单引号 |
| FILL_ME_LIANGXINYUN_SUBSCRIPTION_URL | 良心云的同类YAML订阅，不支持Base64 URI节点列表 |
| FILL_ME_PROXY_HOST | 原Loongproxy美国ISP主机，字符串 |
| FILL_ME_PROXY_PORT | 原端口，填写整数 |
| FILL_ME_USERNAME | 原用户名，字符串 |
| FILL_ME_PASSWORD | 原密码，字符串；内部单引号写为两个单引号 |

以下仅为**虚构示例，不可直接使用**：两个订阅为https://example.invalid/ikuuu.yaml、https://example.invalid/liangxinyun.yaml；ISP server为proxy.example.invalid、port为1080、username为DEMO_USER、password为DEMO_PASSWORD。只替换对应占位值，保留TikTok-ISP-Local、socks5、udp:false、dialer-proxy: TikTok首跳、命名提供商、过滤和检测字段。

真实订阅、令牌、节点地址和认证、面板密钥只保存在用户本地，不提交Git/GitHub、Release或公开日志。

## 应用、设置与完整回退

一套完整云覆写与一套配对本地模块匹配同一配置完整路径，云在本地上方；只启用一套完整方案。正式发布后，用户将云模块改回原main滚动地址，更新后重启OpenClash，本地模块继续使用。

回退须恢复v1.0.8完整云模块及其配对本地模块、原顺序与配置匹配，再统一重启，确认普通代理、TikTok、直连恢复；不能只关闭云模块而留下无法配对的节点引用。无需卸载控制器或服务。

OpenClash设置建议和操作路径保留在SETUP.md。实际IPv6代理/Mix与原建议关闭存在偏差，核心/DNS ipv6仍false，TUN system启用、禁用QUIC启用；本次只记录已验收状态，不改运行模式、DNS、IPv6/TUN、QUIC或其他插件开关。

[完整需求D1–D13/F1–F4](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/REQUIREMENTS.md) · [设置与回退](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/SETUP.md) · [环境记录](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/ENVIRONMENT.json) · [验证记录](https://github.com/yang137197/openclash-custom-rules/blob/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/VALIDATION.md)
