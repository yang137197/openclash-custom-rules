# v1.0.15 本地验证

tiktok-router-loongproxy-jp-us · 2026-12-17 · candidate · [逐项结果与摘要](VALIDATION.json)。未连接用户路由器、旧机场或 Flybit。使用 OpenClash `e553e82` 的官方 `YAML.rb`、Ruby 4.0.10 和 Mihomo v1.19.34 Windows amd64 真实内核及回环服务。

仓库单元测试 95 项通过，覆盖手选、仅第二订阅、拒绝项、旧筛选删除、手动规则自由维护及历史版本保护。

## 直接更换订阅

`scripts/verify_media_switch.py --version 1.0.15` 的 21 项检查通过。保留 v1.0.13 配对本地模板的旧 filter、path 和前缀设置。旧固定路径放入模拟旧节点缓存。只改第二 URL 后执行官方合并，对照原模板合并结果，除 URL 外运行配置相同。两个合并结果均无旧 filter 和 path。

- 首次启动即加载模拟新源，未请求旧源。REJECT 首位，另有五个不同名称的 HTTP 节点和一个 AnyTLS 节点。验证了 AnyTLS 的解析与入组，未验证其握手或服务质量。
- 手选前请求被拒绝。手选第二节点后流量经过该节点，模拟故障时请求失败，未使用其他代理或直连。恢复后通过同一节点。
- 保持 URL 不变，在订阅中删除已选节点并刷新。组返回 REJECT，连接被拒绝。手选另一个节点后恢复。未缓存的空订阅只剩 REJECT。相同名称重新出现或服务器变化时，内核可能沿用之前的同名选择。

## 原业务与隔离

`scripts/verify_dual_subscription_native.py --version 1.0.15` 的 101 项检查通过。官方合并后检查原业务配置、DNS、组成员与手动选择。触发真实健康检测，确认所选节点已判定故障仍维持原选择。手动换到另一节点后原节点恢复也未抢回。其余覆盖 TikTok 双跳、俄罗斯、默认代理、媒体、下载、.cn 和手动直连。

v1.0.13、v1.0.14 各 100 项回归与 v1.0.14 的 19 项换源检查结果均与历史报告一致。固定版本与滚动模块保持原样。

[目标内核的选项查找逻辑](https://github.com/MetaCubeX/mihomo/blob/bc76c1398c6e70089367a30169d0df7c7f77c42d/adapter/outboundgroup/selector.go#L96-L105)在当前列表找不到已选名称时使用首项。目标设备 alpha-gbc76c13 的实际运行、真实订阅内容、测速与播放仍须依照[实机步骤](SETUP.md)验证。
