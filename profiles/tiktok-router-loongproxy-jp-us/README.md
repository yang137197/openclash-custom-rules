# tiktok-router-loongproxy-jp-us

**v1.0.13 stable**。用户确认本版测试通过，2026-12-15 授权发布。已核对 2026-12-14 21:56:02 调试日志及用户补充的模块顺序。五组原生策略，无独立控制器、服务安装或面板定制。

## 当前正式版

- [v1.0.13 GitHub Release](https://github.com/yang137197/openclash-custom-rules/releases/tag/tiktok-router-loongproxy-jp-us-v1.0.13)
- [v1.0.13 正式需求与验收范围](versions/v1.0.13/REQUIREMENTS.md)
- [v1.0.13 设置、应用与完整回退](versions/v1.0.13/SETUP.md)
- [v1.0.13 环境记录](versions/v1.0.13/ENVIRONMENT.json)
- [v1.0.13 本地和实机验证](versions/v1.0.13/VALIDATION.md)
- [v1.0.13 唯一本地占位模板](versions/v1.0.13/local-tiktok-proxy.conf)
- [v1.0.13 固定完整云覆写](versions/v1.0.13/openclash-overwrite.conf)

v1.0.13 固定完整云覆写：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/openclash-overwrite.conf

## 日常滚动订阅

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf

已测试 v1.0.13 的用户可保留已填写的配对本地模块，将云模块切回上述 main 地址，更新后重启 OpenClash。由 v1.0.9 或更早版本升级时，先按设置说明迁移本地模板，再一起启用。仅更新云模块无法继承专用 DNS。

本地模块随完整 iKuuu 配置合并提取匹配节点入口的 TCP DNS。完整订阅建议每天 04:00 更新，提供商每小时独立刷新。仅刷新提供商不会重算 DNS。

## 业务边界

TikTok首跳及 ikuuu-默认代理仅用 iKuuu 日本 Z 数字 IEPL。俄罗斯组仅用 iKuuu 俄罗斯节点。三组按各自订阅顺序回退。良心云-日本专线流媒体按专线、高速编号回退。Tiktok美国出口测速固定 TikTok-ISP-Local，经 TikTok首跳。五组及提供商每 60 秒检测，5 秒超时，期望 HTTP 204。GLOBAL 不定时检测。

私网/局域网 DIRECT → .cn 直连 → TikTok 专用 ISP 及紧邻 REJECT → 俄罗斯 → 指定流媒体与下载走良心云 → Google 默认代理 → Manual-Direct → CN 域名/IP DIRECT → ikuuu-默认代理。俄罗斯和良心云分类均排除手动直连、CN 域名和已解析 CN IP。

TikTok UDP进入核心时按保护规则REJECT，不因此更换美国ISP出口。Claude/AI和普通网页/API默认iKuuu，指定流媒体及下载走良心云。健康204不代表带宽或解锁，具体名单和限制见合同。

手动直连唯一源仍为rules/manual-direct.yaml，不锁定域名清单、数量或源哈希；工作流生成同一滚动模块和哈希。先确认同步成功，再更新并重启。已发布版本不随日常源修改。

## 开发候选

候选版 **v1.0.16** 将媒体提供商统一为 `dual-flybit`。同版云覆写和本地模板须成对更换。Flybit 全部可加载节点自动测速、仅手选，缺少有效选择时拒绝流量。已提供[固定测试云覆写](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/869dfb1b2916288bc5926732e00ff6a2b2f899ac/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/openclash-overwrite.conf)和[同版本地模板](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/869dfb1b2916288bc5926732e00ff6a2b2f899ac/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/local-tiktok-proxy.conf)。用户已验收，待核对本版调试日志。

[需求](versions/v1.0.16/REQUIREMENTS.md) · [配对与回退](versions/v1.0.16/SETUP.md) · [本地模板](versions/v1.0.16/local-tiktok-proxy.conf) · [云覆写文件](versions/v1.0.16/openclash-overwrite.conf) · [验证记录](versions/v1.0.16/VALIDATION.md)

候选版 **v1.0.15** 直接将第二订阅替换为 Flybit。「Flybit-流媒体」纳入该订阅全部可加载节点，自动测速、仅手动选择，第一次使用请先从 REJECT 切换到节点。待实机验证。

[需求](versions/v1.0.15/REQUIREMENTS.md) · [直接替换与回退](versions/v1.0.15/SETUP.md) · [云模块文件](versions/v1.0.15/openclash-overwrite.conf) · [验证记录](versions/v1.0.15/VALIDATION.md)

上一候选版 **v1.0.14** 支持只换本地第二订阅 URL，全量纳入流媒体与下载节点。复用 v1.0.13 本地模块。已完成本地验证，待实机验收，正式滚动入口保持原版。

[需求](versions/v1.0.14/REQUIREMENTS.md) · [换源与回退](versions/v1.0.14/SETUP.md) · [云模块文件](versions/v1.0.14/openclash-overwrite.conf) · [验证记录](versions/v1.0.14/VALIDATION.md)

## 历史版本

- [v1.0.12](versions/v1.0.12/REQUIREMENTS.md) 为静态 DNS 候选，[v1.0.11](versions/v1.0.11/REQUIREMENTS.md) 为 .cn 直连候选，[v1.0.10](versions/v1.0.10/REQUIREMENTS.md) 为俄罗斯分流候选。三版均保留开发记录，未单独发布。
- [v1.0.9](versions/v1.0.9/SETUP.md) 为上一正式版，iKuuu 日本组采用顺序故障回退。
- v1.0.8 为双订阅正式版，两个 iKuuu 组使用 url-test。

v1.0.7：自动化手动直连生成和滚动同步，用户于2026-10-28验收。v1.0.6及更早发布快照保留。原方案早期Claude经ISP、默认美国和手选首跳要求由v1.0.8明确重构替代，旧合同不改写。

- v1.0.1 candidate：历史未验收的Samsung更新域名直连候选。
- v1.0.2 candidate：历史未验收的Claude Code端点候选。
- v1.0.3 candidate：历史未验收的Claude/Anthropic第一方域名候选。
