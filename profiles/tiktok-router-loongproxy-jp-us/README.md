# tiktok-router-loongproxy-jp-us

**v1.0.16 stable**。2026-12-18 用户确认验收。已核对当天 09:37:53 的调试日志及用户补充的模块顺序。 使用原生策略，无独立控制器、服务安装或面板定制。

## 当前正式版

- [v1.0.16 GitHub Release](https://github.com/yang137197/openclash-custom-rules/releases/tag/tiktok-router-loongproxy-jp-us-v1.0.16)
- [v1.0.16 正式需求与验收范围](versions/v1.0.16/REQUIREMENTS.md)
- [v1.0.16 设置、应用与完整回退](versions/v1.0.16/SETUP.md)
- [v1.0.16 环境记录](versions/v1.0.16/ENVIRONMENT.json)
- [v1.0.16 本地和实机验证](versions/v1.0.16/VALIDATION.md)
- [v1.0.16 唯一本地占位模板](versions/v1.0.16/local-tiktok-proxy.conf)
- [v1.0.16 固定完整云覆写](versions/v1.0.16/openclash-overwrite.conf)

v1.0.16 固定完整云覆写：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.16/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/openclash-overwrite.conf

## 日常滚动订阅

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf

已使用 v1.0.16 固定测试链接的用户可保留已填写的同版本地模块。需要后续直连更新时，将完整云覆写切回原 main 滚动地址，更新后重启 OpenClash。旧版用户请在同一次重启前更换云覆写和本地模板，避免提供商键名不匹配。

本地模块随完整 iKuuu 配置合并提取匹配节点入口的 TCP DNS。完整订阅建议每天 04:00 更新，提供商每小时独立刷新。仅刷新提供商不会重算 DNS。

## Flybit 手选设置

进入 **服务 → OpenClash → 插件设置 → 流媒体增强**，建议关闭「自动选择解锁节点」并点击「保存配置」。Netflix、Disney+ 和 HBO Max 共用 `Flybit-流媒体`，其中一个平台的解锁检测如果改了节点，其他使用该组的新连接也会受影响。关闭后每 60 秒的健康检查照常运行。[完整设置](versions/v1.0.16/SETUP.md#openclash-设置建议)

## 业务边界

TikTok首跳及 ikuuu-默认代理仅用 iKuuu 日本 Z 数字 IEPL。俄罗斯组仅用 iKuuu 俄罗斯节点。三组按各自订阅顺序回退。Flybit-流媒体仅纳入 dual-flybit 的全部可加载节点。自动检测、仅手选，无有效选择时使用 REJECT，故障或恢复不自动切换。Tiktok美国出口测速固定 TikTok-ISP-Local，经 TikTok首跳。五组及提供商每 60 秒检测，5 秒超时，期望 HTTP 204。GLOBAL 不定时检测。

私网/局域网 DIRECT → .cn 直连 → TikTok 专用 ISP 及紧邻 REJECT → 俄罗斯 → 指定流媒体与下载走 Flybit → Google 默认代理 → Manual-Direct → CN 域名/IP DIRECT → ikuuu-默认代理。俄罗斯和 Flybit分类均排除手动直连、CN 域名和已解析 CN IP。

TikTok UDP进入核心时按保护规则REJECT，不因此更换美国ISP出口。Claude/AI和普通网页/API默认iKuuu，指定流媒体及下载走 Flybit。健康204不代表带宽或解锁，具体名单和限制见合同。

手动直连唯一源仍为rules/manual-direct.yaml，不锁定域名清单、数量或源哈希；工作流生成同一滚动模块和哈希。先确认同步成功，再更新并重启。已发布版本不随日常源修改。

## 历史版本

- [v1.0.15](versions/v1.0.15/REQUIREMENTS.md) 与 [v1.0.14](versions/v1.0.14/REQUIREMENTS.md) 为媒体订阅替换的历史 candidate，使用旧键名，不能与当前模板混用。
- [v1.0.13](versions/v1.0.13/SETUP.md) 为上一正式版，加入 iKuuu 节点 DNS 继承。回退时使用其固定链接及备份的配对本地模块。

- [v1.0.12](versions/v1.0.12/REQUIREMENTS.md) 为静态 DNS 候选，[v1.0.11](versions/v1.0.11/REQUIREMENTS.md) 为 .cn 直连候选，[v1.0.10](versions/v1.0.10/REQUIREMENTS.md) 为俄罗斯分流候选。三版均保留开发记录，未单独发布。
- [v1.0.9](versions/v1.0.9/SETUP.md) 为正式版，iKuuu 日本组采用顺序故障回退。
- v1.0.8 为双订阅正式版，两个 iKuuu 组使用 url-test。

v1.0.7：自动化手动直连生成和滚动同步，用户于2026-10-28验收。v1.0.6及更早发布快照保留。原方案早期Claude经ISP、默认美国和手选首跳要求由v1.0.8明确重构替代，旧合同不改写。

- v1.0.1 candidate：历史未验收的Samsung更新域名直连候选。
- v1.0.2 candidate：历史未验收的Claude Code端点候选。
- v1.0.3 candidate：历史未验收的Claude/Anthropic第一方域名候选。
