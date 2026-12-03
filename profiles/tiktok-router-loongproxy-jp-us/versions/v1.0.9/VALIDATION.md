# v1.0.9 本地验证与证据边界

状态：candidate，待用户 CatWrt 实机验证。2026-12-03 本地60项Python回归与41项原生核心合成场景通过；同轮v1.0.8的36项原生回归通过。原始实机日志尚未提供，GitHub CI尚未运行，不把本地通过写成实机或CI通过。

## 改动范围

相对v1.0.8，TikTok首跳、ikuuu-默认代理 的 type 从url-test改为fallback，删除各自的tolerance:0。节点筛选、提供商、另外两组、DNS、路由、检测参数均未变。本地占位模板逐字节相同。

已比较Git基线：rules/manual-direct.yaml与正式main滚动模块均保持原字节；catalog.currentVersion仍为1.0.8，未修改历史快照。候选生成时inline直连与当前源逐项同序一致，不将当前数量或源哈希设为永久约束。

范围校验拒绝两组改回最低延迟、放宽节点筛选、混入另一机场、ISP增加DIRECT、增加自定义GLOBAL、删除TikTok保护规则、开启ISP UDP或改变本地检测参数等越界变化。

## 原生核心合成场景

先经官方OpenClash `e553e82e01c697aefbe1555261a503f425e00ccd` 的YAML.rb进行真实合并，再用Windows Mihomo v1.19.34解析并运行。仅监听127.0.0.1，提供商、HTTP首跳、SOCKS5 ISP、目标站点、DNS和地理规则均为本地合成数据，不访问路由器或真实订阅。

本候选通过的关键场景包括：前序iKuuu节点健康时不因后序节点更快而改选；后序延迟进一步下降仍不切换；前序节点失败后两组故障转移；恢复后两组返回优先节点；故障转移后的固定ISP完整探测确实经过备用首跳。良心云保持专线顺序、专线全故障转高速、恢复回切；既有流媒体/默认/下载/直连命中保持。

首轮与稳定版并行运行时，候选“前序节点应被选中”检查失败；当时未保留iKuuu节点状态，**未确认根因**。补充失败诊断后单独复测41项通过；同时把Python本地监听队列从小于探测并发数的默认值扩大到128，之后候选41项与稳定版36项并行回归均通过。该队列只影响桌面夹具，不改变路由器配置；不能据此声称生产核心存在该故障或已修复路由器稳定性。

工具：Python3.12、PyYAML6.0.2、便携Ruby4.0.10。Ruby仅用于桌面合并，不安装到路由器。YAML.rb SHA-256为1249abf411e1df9e8fe542fb3584f34a27e6e3a587942e5d9f759a32b1bd8261；本地核心EXE哈希见VALIDATION.json。JSON保留本轮合成场景与失败记录，不含真实凭据。

## 重现命令

```text
python -m unittest discover -s scripts -p "test_*.py"
python scripts/validate_repository.py --base-ref origin/main
git diff --check
python scripts/verify_dual_subscription_native.py --version 1.0.9 --core <本地Mihomo路径> --ruby <本地Ruby路径> --official-yaml <已校验YAML.rb路径> --report <临时报表路径>
```

CI已增加候选与稳定版两次原生测试。候选分支同步后使用固定提交URL测试；本报告只记录本地结果，远程工作流结果另行核对，不能声称CI已通过。

## 尚未验证

目标设备当前版本/设置、当前alpha核心上的故障与恢复、两订阅更新后的顺序、面板关闭后的持续检测、真实SS/TLS链路、TikTok播放、流媒体解锁/带宽及完整回退，均待用户验证。v1.0.8的2026-11-26环境与验收只作历史参考。

原生fallback不统计近期稳定性，不比较最低延迟，单次失败/恢复可能触发切换/回切；本候选不保证减少所有抖动或保持已有TCP连接。用户接受的是此原生限制，不是完整历史稳定性算法。正式发布与滚动同步须等待本候选实机验收。
