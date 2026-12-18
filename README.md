# OpenClash 远程覆写规则

当前正式方案为 **tiktok-router-loongproxy-jp-us v1.0.13 / stable**。用户确认本版测试通过，2026-12-15 授权发布。已核对 2026-12-14 21:56:02 调试日志及用户补充的模块顺序。本版从 iKuuu 完整订阅继承节点专用 DNS，保留 TikTok 固定美国出口，无需安装服务。

## 方案目录

| 方案 | 适用需求 | 稳定版本 | Release | 固定覆写链接 | 部署与设置 |
|---|---|---|---|---|---|
| [tiktok-router-loongproxy-jp-us](profiles/tiktok-router-loongproxy-jp-us/README.md) | iKuuu日本顺序首跳/默认代理、Loongproxy美国TikTok出口、良心云日本顺序流媒体、俄罗斯分流、.cn 及手动直连 | v1.0.13 | [Release](https://github.com/yang137197/openclash-custom-rules/releases/tag/tiktok-router-loongproxy-jp-us-v1.0.13) | [v1.0.13 YAML](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/openclash-overwrite.conf) | [设置与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/SETUP.md) |

## 开发候选

候选版 **v1.0.16** 将媒体提供商统一为 `dual-flybit`。同版云覆写和本地模板须成对更换。Flybit 全部可加载节点自动测速、仅手选，缺少有效选择时拒绝流量。已提供[固定测试云覆写](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/869dfb1b2916288bc5926732e00ff6a2b2f899ac/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/openclash-overwrite.conf)和[同版本地模板](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/869dfb1b2916288bc5926732e00ff6a2b2f899ac/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/local-tiktok-proxy.conf)。用户已验收，待核对本版调试日志。

[需求](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/REQUIREMENTS.md) · [配对与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/SETUP.md) · [本地模板](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/local-tiktok-proxy.conf) · [云覆写文件](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/openclash-overwrite.conf) · [验证记录](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/VALIDATION.md)

候选版 **v1.0.15** 直接将第二订阅替换为 Flybit。「Flybit-流媒体」纳入该订阅全部可加载节点，自动测速、仅手动选择，第一次使用请先从 REJECT 切换到节点。待实机验证。

[需求](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.15/REQUIREMENTS.md) · [直接替换与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.15/SETUP.md) · [云模块文件](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.15/openclash-overwrite.conf) · [验证记录](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.15/VALIDATION.md)

上一候选版 **v1.0.14** 支持只换本地第二订阅 URL，全量纳入流媒体与下载节点。复用 v1.0.13 本地模块。已完成本地验证，待实机验收，正式滚动入口保持原版。

[需求](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.14/REQUIREMENTS.md) · [换源与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.14/SETUP.md) · [云模块文件](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.14/openclash-overwrite.conf) · [验证记录](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.14/VALIDATION.md)

## 日常滚动覆写订阅

[需求 A1–A6](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/REQUIREMENTS.md) · [配对升级与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/SETUP.md) · [验收记录](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/VALIDATION.md)

本地模块随完整 iKuuu 配置合并提取匹配节点入口的 TCP DNS。完整订阅建议每天 04:00 更新，提供商每小时独立刷新。仅刷新提供商不会重算 DNS。

继续使用以下地址，可同步后续手动直连规则更新。

```text
https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf
```

已测试 v1.0.13 的用户可保留已填写的配对本地模块，将云模块切回上述 main 地址，更新后重启 OpenClash。由 v1.0.9 或更早版本升级时，先按设置说明迁移本地模板，再一起启用。仅更新云模块无法继承专用 DNS。

## 五组分工

| 策略组 | 选择与用途 |
|---|---|
| TikTok首跳 | 仅iKuuu日本Z数字IEPL，自动检测、按订阅顺序故障回退 |
| Tiktok美国出口测速 | 固定原Loongproxy美国ISP，经TikTok首跳检测完整代理链 |
| 良心云-日本专线流媒体 | 仅良心云日本专线流媒体/高速CUCM，按两位编号专线→高速顺序故障切换和恢复 |
| ikuuu-默认代理 | 仅iKuuu日本节点，按订阅顺序故障回退；Google、AI/Claude、网页/API等默认代理 |
| 俄罗斯 | 仅 iKuuu 俄罗斯节点，按订阅顺序故障回退，覆盖 Ozon、VK 等 |

五组及提供商60秒/5000毫秒/204检测；GLOBAL不定时检测。不改面板。指定流媒体、网盘、游戏平台和专用下载域名走良心云，国内/局域网和手动直连保留；TikTok不回退普通机场或DIRECT。完整平台名单、排序及限制见[合同](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/REQUIREMENTS.md)。

## 手动直连与版本维护

rules/manual-direct.yaml是唯一手动直连源。payload中的合法DOMAIN/DOMAIN-SUFFIX可任意增删，不固定清单、数量或源哈希；保留语法和逐项同序同步校验及重复项。提交main后等待Sync manual direct rules工作流和生成提交成功，再更新同一滚动云模块并重启。日常数据维护不创建版本/Release，不改已发布快照。

v1.0.13 是当前正式版；v1.0.9及更早发布快照、标签和Release保留且不可改写。大版本更新/重构创建递增候选，实机验收后同步原滚动地址。开发与发布门禁见[DEVELOPMENT_RULES.md](DEVELOPMENT_RULES.md)。更换工具时在已打开仓库中说“请你先读取仓库，我们继续开发”。

## 固定版本

标签固定覆写不会随日常直连源更新：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.13/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/openclash-overwrite.conf

Release只附一个.conf本地占位模板；两个订阅和ISP真实值仅保存在用户本地，禁止提交Git/GitHub。字段说明和虚构示例写在Release正文。
