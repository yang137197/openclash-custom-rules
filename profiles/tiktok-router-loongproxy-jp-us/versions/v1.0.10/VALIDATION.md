# v1.0.10 候选验证记录

状态：candidate；2026-12-04本地合成验证通过，**尚未实机验收**。详细用例及工件哈希见VALIDATION.json，规则来源见RULE_SOURCES.json。

## 原生核心与官方合并

- Windows真实Mihomo v1.19.34，官方OpenClash YAML.rb固定e553e82提交；Ruby4.0.10运行官方YAML.overwrite。原生脚本同时用于Linux CI，不用自写合并逻辑代替官方行为。
- v1.0.10通过66项：云仅覆盖iKuuu provider filter、私有字段结构保留；现有四组定义不变；日本/俄罗斯节点及两机场隔离；按订阅顺序故障与恢复；真实category-ru.mrs匹配Ozon、VK、Yandex等；域名边界及Manual-Direct/CN直连；原TikTok日本首跳→固定ISP；俄罗斯全部节点失败不向日本/良心云/DIRECT兜底。
- v1.0.9基线41项回归通过。整个测试只连接本机回环服务，假订阅/节点/认证和本机DNS；没有访问路由器、使用真实订阅或安装服务。MRS在启动测试前下载并固定SHA256，运行时不连接俄罗斯平台服务器。
- 初次负向断言误将核心触发的后台健康检测记为业务兜底；已按请求主机区分记录，未修改候选运行配置来迁就测试。最终用例证明请求失败且没有业务连接绕过俄罗斯组。

核心夹具将测试URL换成本机HTTP 204、手动直连路由样本换成合成域名；真实直连payload在官方合并后先逐项同序核对。不能将本机HEAD/204成功视作目标路由器的HTTPS可达、带宽、解锁或播放证明。

## 范围与发布边界

65项单元测试、仓库验证（比较origin/main）、手动源生成一致性和diff空白检查通过。合成用例数量仅为本次执行记录，不是配置约束。

范围校验只允许追加俄罗斯组、扩展iKuuu provider filter、增加两个域名提供商和两条带直连排除的规则；其他字段相同。本地模板与v1.0.9逐字节相同，规则源未改。正式滚动文件和latestModuleSha256继续对应v1.0.9，已发布快照不改。

验证命令：

```text
python -m unittest discover -s scripts -p "test_*.py"
python scripts/validate_repository.py --base-ref origin/main
python scripts/verify_dual_subscription_native.py --version 1.0.10 --core <core> --ruby <ruby> --official-yaml <YAML.rb> --russia-rules <category-ru.mrs> --report <temp-report.json>
git diff --check
```

## 实机待验

ENVIRONMENT.json为pending，未将v1.0.9旧日志变成本版证据。待用户手动验证真实俄罗斯节点筛选/出口地区、Ozon买家及卖家、VK、面板关闭后检测、可控故障与恢复、原TikTok/普通代理/良心云/直连以及完整v1.0.9回退。远程MRS首次下载和后续自动更新可达性尚未实机确认。不发布stable或同步正式滚动，直至本候选验收通过。
