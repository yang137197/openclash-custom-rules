# v1.0.14 本地验证记录

tiktok-router-loongproxy-jp-us · candidate · 2026-12-17。基线 `c9aa467`。详见[逐项结果和文件摘要](VALIDATION.json)。测试没有访问用户路由器或真实机场。

| 验证范围 | 本地结果 |
|---|---|
| 仓库单元测试 | 89 项通过。包含本地模板原样复用、媒体变化范围、空组保护、DNS、TikTok、手动直连自由增删和不可变版本检查 |
| v1.0.13 重跑 | 100 项通过，报告与已保存的 native 结果一致 |
| v1.0.14 官方合并和真实内核 | 100 项通过。覆盖节点排序、故障与恢复、媒体路由、普通代理、TikTok 固定链、俄罗斯、.cn、手动直连和 DNS 继承 |
| 独立换源测试 | 19 项通过。共用同一个临时内核目录，先后启动四次。逐次比较官方合并结果，只有第二订阅 URL 不同 |

使用 OpenClash `e553e82` 的 `YAML.rb`、Ruby 4.0.10 和 Mihomo v1.19.34 Windows amd64。官方合并保留 v1.0.13 配对本地模块的唯一 DNS 操作。合并结果中第二提供商旧 `filter`、`path` 消失。与当前手动直连源逐项比对，不限定数量或源哈希。

## 换源实验

`scripts/verify_media_switch.py` 只使用回环 HTTP 服务、虚构节点和隔离的媒体组。A、B 与空源共用同一主机和路径，仅 URL 查询参数不同。按以下顺序验证组成员、首选项和真实代理请求。

1. A 的高速节点排在专线前，组内专线 01 仍优先。
2. 换为 B 后，Sydney、香港、Frankfurt、任意名称和日本 Z01 五项都进入组，顺序与 B 一致，实际请求经 B 首个代理。
3. 恢复 A 后重新通过原专线代理。允许命中 A 自己的缓存。
4. 换为未缓存的空节点列表后只剩 REJECT，请求未到达测试目标。该结论限于此次空源，无法推断同一 URL 刷新异常时缓存一定清空。

[Mihomo 提供商路径实现](https://github.com/MetaCubeX/mihomo/blob/bc76c1398c6e70089367a30169d0df7c7f77c42d/adapter/provider/parser.go#L79-L86)和[按条件依次筛选的实现](https://github.com/MetaCubeX/mihomo/blob/bc76c1398c6e70089367a30169d0df7c7f77c42d/adapter/outboundgroup/groupbase.go#L142-L155)用于核对目标构建的机制。实际执行的是上列 Windows 内核。回环结果仅证明所测合并与内核行为。

## 尚待核对

[目标环境](ENVIRONMENT.json)由用户确认沿用旧设备。本候选尚未在 alpha-gbc76c13 上运行。按[实机步骤](SETUP.md)确认完整插件合并、地址切换与回退、当前机场协议和下载可达性、实际吞吐量、播放与其余业务分流。待脱敏日志和本版用户验收。正式版、滚动地址与已发布记录保持不变。
