# OpenClash 远程覆写规则

当前正式方案为 **tiktok-router-loongproxy-jp-us v1.0.9 / stable**。用户于2026-12-04确认验收通过，同日调试日志和模块顺序截图已核对，原生双订阅方案沿原版本线迭代，无独立控制器或安装服务。

## 方案目录

| 方案 | 适用需求 | 稳定版本 | Release | 固定覆写链接 | 部署与设置 |
|---|---|---|---|---|---|
| [tiktok-router-loongproxy-jp-us](profiles/tiktok-router-loongproxy-jp-us/README.md) | iKuuu日本顺序首跳/默认代理、Loongproxy美国TikTok出口、良心云日本顺序流媒体、国内及手动直连 | v1.0.9 | [Release](https://github.com/yang137197/openclash-custom-rules/releases/tag/tiktok-router-loongproxy-jp-us-v1.0.9) | [v1.0.9 YAML](https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/openclash-overwrite.conf) | [设置与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/SETUP.md) |

## 日常滚动覆写订阅

最新开发候选 [v1.0.13 自动继承 iKuuu 节点 DNS](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/REQUIREMENTS.md)。在本地模块合并时从完整订阅读取映射，云模块保留 v1.0.12 的分流。见[应用、更新频率与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/SETUP.md)及[验证记录](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.13/VALIDATION.md)。等待实机验证，正式滚动仍为 v1.0.9。

此前候选 [v1.0.12 iKuuu 节点专用 DNS](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.12/REQUIREMENTS.md) 继承 v1.0.11 的 .cn 直连与俄罗斯分流。需要同时更新云模块和已填写的本地模块，见[应用与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.12/SETUP.md)。等待实机验证，正式滚动仍为 v1.0.9。

开发候选：[v1.0.11 全部.cn域名直连](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.11/REQUIREMENTS.md)，继承俄罗斯候选及当前手动清单；[应用与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.11/SETUP.md)。待实机验收，正式滚动仍v1.0.9。

开发候选：[v1.0.10 俄罗斯分流](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.10/REQUIREMENTS.md)，待实机验收；[应用与回退](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.10/SETUP.md)。正式滚动仍为v1.0.9。

本版仅两个iKuuu组由最低延迟改为原生顺序fallback；不筛选近期稳定性、不保证最低延迟，前序恢复会回切。运行文件与已验收候选原字节相同。

继续使用原地址，正式发布后包含v1.0.9；以后手动直连域名仍通过此地址更新：

```text
https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf
```

已完成候选测试的用户保留配对本地模块，把云模块的候选固定提交URL改回上面main地址，更新并重启OpenClash。v1.0.8/v1.0.9本地模板逐字节相同，可继续使用原已填写模块；不要混用旧的日本-入口引用。

## 四组分工

| 策略组 | 选择与用途 |
|---|---|
| TikTok首跳 | 仅iKuuu日本Z数字IEPL，自动检测、按订阅顺序故障回退 |
| Tiktok美国出口测速 | 固定原Loongproxy美国ISP，经TikTok首跳检测完整代理链 |
| 良心云-日本专线流媒体 | 仅良心云日本专线流媒体/高速CUCM，按两位编号专线→高速顺序故障切换和恢复 |
| ikuuu-默认代理 | 仅iKuuu日本节点，按订阅顺序故障回退；Google、AI/Claude、网页/API等默认代理 |

四组及提供商60秒/5000毫秒/204检测；GLOBAL不定时检测。不改面板。指定流媒体、网盘、游戏平台和专用下载域名走良心云，国内/局域网和手动直连保留；TikTok不回退普通机场或DIRECT。完整平台名单、排序及限制见[合同](profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/REQUIREMENTS.md)。

## 手动直连与版本维护

rules/manual-direct.yaml是唯一手动直连源。payload中的合法DOMAIN/DOMAIN-SUFFIX可任意增删，不固定清单、数量或源哈希；保留语法和逐项同序同步校验及重复项。提交main后等待Sync manual direct rules工作流和生成提交成功，再更新同一滚动云模块并重启。日常数据维护不创建版本/Release，不改已发布快照。

v1.0.9 是当前正式版；v1.0.8及更早发布快照、标签和Release保留且不可改写。大版本更新/重构创建递增候选，实机验收后同步原滚动地址。开发与发布门禁见[DEVELOPMENT_RULES.md](DEVELOPMENT_RULES.md)。更换工具时在已打开仓库中说“请你先读取仓库，我们继续开发”。

## 固定版本

标签固定覆写不会随日常直连源更新：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/openclash-overwrite.conf

Release只附一个.conf本地占位模板；两个订阅和ISP真实值仅保存在用户本地，禁止提交Git/GitHub。字段说明和虚构示例写在Release正文。
