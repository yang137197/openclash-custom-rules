# tiktok-router-loongproxy-jp-us

**v1.0.9 stable**：用户于2026-12-04确认验收并授权发布；同日10:16:59调试日志及模块顺序截图已核对。四组原生自动策略，无独立控制器、服务安装或面板定制。

## 当前正式版

- [v1.0.9 GitHub Release](https://github.com/yang137197/openclash-custom-rules/releases/tag/tiktok-router-loongproxy-jp-us-v1.0.9)
- [v1.0.9 正式需求与验收范围](versions/v1.0.9/REQUIREMENTS.md)
- [v1.0.9 设置、应用与完整回退](versions/v1.0.9/SETUP.md)
- [v1.0.9 环境记录](versions/v1.0.9/ENVIRONMENT.json)
- [v1.0.9 本地和实机验证](versions/v1.0.9/VALIDATION.md)
- [v1.0.9 唯一本地占位模板](versions/v1.0.9/local-tiktok-proxy.conf)
- [v1.0.9 固定完整云覆写](versions/v1.0.9/openclash-overwrite.conf)

v1.0.9 固定完整云覆写：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/openclash-overwrite.conf

## 日常滚动订阅

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf

云模块使用原main远程订阅，配对本地模块保存两个机场订阅及原Loongproxy美国ISP参数。已验收候选的云/本地模板与正式运行文件逐字节相同，只需把云订阅改回原main地址并更新、重启；不重填凭据。

## 业务边界

TikTok首跳：仅iKuuu日本Z数字IEPL按订阅顺序fallback；Tiktok美国出口测速：固定本地TikTok-ISP-Local，socks5/udp:false/dialer-proxy: TikTok首跳；良心云-日本专线流媒体：日本专线与高速01–99编号顺序fallback；ikuuu-默认代理：iKuuu日本按订阅顺序fallback。四组/提供商60秒/5秒/204检测，GLOBAL不检测。

TikTok UDP进入核心时按保护规则REJECT，不因此更换美国ISP出口。Claude/AI和普通网页/API默认iKuuu，指定流媒体及下载走良心云。健康204不代表带宽或解锁，具体名单和限制见合同。

手动直连唯一源仍为rules/manual-direct.yaml，不锁定域名清单、数量或源哈希；工作流生成同一滚动模块和哈希。先确认同步成功，再更新并重启。已发布版本不随日常源修改。

## 历史版本

v1.0.13 / candidate · [自动继承 iKuuu 节点 DNS](versions/v1.0.13/REQUIREMENTS.md) · [完整云覆写](versions/v1.0.13/openclash-overwrite.conf) · [本地模板](versions/v1.0.13/local-tiktok-proxy.conf) · [操作与更新频率](versions/v1.0.13/SETUP.md) · [验证](versions/v1.0.13/VALIDATION.md) · [实机待验](versions/v1.0.13/ENVIRONMENT.json)。本地模块先读取节点映射，云模块再覆盖普通业务 DNS。正式滚动未变。

v1.0.12 / candidate：[节点专用 DNS 需求](versions/v1.0.12/REQUIREMENTS.md)、[手动应用与回退](versions/v1.0.12/SETUP.md)、[本地占位模板](versions/v1.0.12/local-tiktok-proxy.conf)、[验证](versions/v1.0.12/VALIDATION.md)、[待验环境](versions/v1.0.12/ENVIRONMENT.json)。仅在本地填写订阅指定的节点域名后缀和 TCP DNS。需配对使用本版云模块，不改路由和检测参数。

v1.0.11 / candidate：[.cn直连需求](versions/v1.0.11/REQUIREMENTS.md)、[手动应用与回退](versions/v1.0.11/SETUP.md)、[验证](versions/v1.0.11/VALIDATION.md)、[待验环境](versions/v1.0.11/ENVIRONMENT.json)。在v1.0.10上仅增加.cn后缀直连，保留其他分流和TikTok链；同步main当前手动清单，不更新正式滚动。

v1.0.10 / candidate：[俄罗斯分流需求](versions/v1.0.10/REQUIREMENTS.md)、[手动应用与回退](versions/v1.0.10/SETUP.md)、[规则来源](versions/v1.0.10/RULE_SOURCES.json)、[验证](versions/v1.0.10/VALIDATION.md)、[待验环境](versions/v1.0.10/ENVIRONMENT.json)。新增iKuuu俄罗斯顺序fallback，现有本地模板不变，正式滚动仍v1.0.9。

v1.0.8：原生双订阅正式版，两个iKuuu组为最低延迟url-test；本版v1.0.9明确改为顺序故障回退，恢复回切，不统计近期稳定性。旧快照保留。

v1.0.7：自动化手动直连生成和滚动同步，用户于2026-10-28验收。v1.0.6及更早发布快照保留。原方案早期Claude经ISP、默认美国和手选首跳要求由v1.0.8明确重构替代，旧合同不改写。

- v1.0.1 candidate：历史未验收的Samsung更新域名直连候选。
- v1.0.2 candidate：历史未验收的Claude Code端点候选。
- v1.0.3 candidate：历史未验收的Claude/Anthropic第一方域名候选。
