# OpenClash 远程覆写规则

当前正式方案为 **tiktok-router-loongproxy-jp-us v1.0.16 / stable**。2026-12-18 用户确认验收。已核对当天 09:37:53 的调试日志及用户补充的模块顺序。 Flybit 专供流媒体与下载，手动选择出口。iKuuu 继续负责 TikTok 日本首跳、默认代理与俄罗斯分流。

## 方案目录

| 方案 | 适用需求 | 稳定版本 | Release | 固定覆写链接 | 部署与设置 |
|---|---|---|---|---|---|
| [tiktok-router-loongproxy-jp-us](profiles/tiktok-router-loongproxy-jp-us/README.md) | iKuuu日本顺序首跳/默认代理、Loongproxy美国TikTok出口、Flybit 全节点手选流媒体、俄罗斯分流、.cn 及手动直连 | v1.0.16 | [Release](https://github.com/yang137197/openclash-custom-rules/releases/tag/tiktok-router-loongproxy-jp-us-v1.0.16) | [v1.0.16 云覆写](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.16/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/openclash-overwrite.conf) | [设置与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/SETUP.md) |

## 日常滚动覆写订阅

[需求 P1–P5](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/REQUIREMENTS.md) · [配对升级与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/SETUP.md) · [验收记录](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/VALIDATION.md)

本地模块随完整 iKuuu 配置合并提取匹配节点入口的 TCP DNS。完整订阅建议每天 04:00 更新，提供商每小时独立刷新。仅刷新提供商不会重算 DNS。

继续使用以下地址，可同步后续手动直连规则更新。

```text
https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf
```

已使用 v1.0.16 固定测试链接的用户可保留已填写的同版本地模块。需要后续直连更新时，将完整云覆写切回原 main 滚动地址，更新后重启 OpenClash。旧版用户请在同一次重启前更换云覆写和本地模板，避免提供商键名不匹配。 [下载 v1.0.16 本地模板](https://github.com/yang137197/openclash-custom-rules/releases/download/tiktok-router-loongproxy-jp-us-v1.0.16/local-tiktok-proxy.conf)。

## 五组分工

| 策略组 | 选择与用途 |
|---|---|
| TikTok首跳 | 仅iKuuu日本Z数字IEPL，自动检测、按订阅顺序故障回退 |
| Tiktok美国出口测速 | 固定原Loongproxy美国ISP，经TikTok首跳检测完整代理链 |
| Flybit-流媒体 | 仅 Flybit 全部可加载节点，自动检测、只手选。无有效选择时使用 REJECT，故障不自动切换 |
| ikuuu-默认代理 | 仅iKuuu日本节点，按订阅顺序故障回退；Google、AI/Claude、网页/API等默认代理 |
| 俄罗斯 | 仅 iKuuu 俄罗斯节点，按订阅顺序故障回退，覆盖 Ozon、VK 等 |

五组及提供商60秒/5000毫秒/204检测；GLOBAL不定时检测。不改面板。指定流媒体、网盘、游戏平台和专用下载域名走 Flybit，国内/局域网和手动直连保留；TikTok不回退普通机场或DIRECT。完整平台名单、排序及限制见[合同](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/REQUIREMENTS.md)。

**保留 Flybit 手选结果**　进入 **服务 → OpenClash → 插件设置 → 流媒体增强**，建议取消勾选「自动选择解锁节点」并点击「保存配置」。该功能可能改写手选节点。关闭后仍每 60 秒检测节点的延迟和可用性。[查看设置说明](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/SETUP.md#openclash-设置建议)

## 手动直连与版本维护

rules/manual-direct.yaml是唯一手动直连源。payload中的合法DOMAIN/DOMAIN-SUFFIX可任意增删，不固定清单、数量或源哈希；保留语法和逐项同序同步校验及重复项。提交main后等待Sync manual direct rules工作流和生成提交成功，再更新同一滚动云模块并重启。日常数据维护不创建版本/Release，不改已发布快照。

v1.0.16 是当前正式版。v1.0.13 及更早发布快照、标签和 Release 保留且不可改写。大版本更新/重构创建递增候选，实机验收后同步原滚动地址。开发与发布门禁见[DEVELOPMENT_RULES.md](DEVELOPMENT_RULES.md)。更换工具时在已打开仓库中说“请你先读取仓库，我们继续开发”。

## 固定版本

标签固定覆写不会随日常直连源更新：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.16/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.16/openclash-overwrite.conf

Release只附一个.conf本地占位模板；两个订阅和ISP真实值仅保存在用户本地，禁止提交Git/GitHub。字段说明和虚构示例写在Release正文。
