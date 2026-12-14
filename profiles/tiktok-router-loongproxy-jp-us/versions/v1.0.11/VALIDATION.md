# v1.0.11 候选验证记录

2026-12-14：**candidate，尚未实机验收**。本地71项单元测试、82项真实Mihomo核心用例通过；详细用例及候选文件哈希见VALIDATION.json。

## 本地原生验证

使用官方OpenClash YAML.rb固定e553e82提交，Ruby4.0.10运行YAML.overwrite，Windows Mihomo v1.19.34运行解析及路由。验证工具仅解压到开发机临时目录，没有安装到系统或路由器。全部业务请求、假节点、认证和DNS均为回环夹具，不使用真实订阅、访问真实平台或接入路由器。

82项包含：官方合并保留新增.cn优先级；未列入CN分类的.cn、多级子域/.com.cn/.net.cn/IDNA、大写.CN、末尾DNS根点均直连；和Google/媒体/俄罗斯/TikTok分类重叠的合成.cn目标也直连；example.cn.evil.example、contains-cn.example、cnn.com仍走默认代理。原非.cn TikTok日本首跳→固定美国ISP链、Ozon/VK/俄罗斯故障及恢复、流媒体、iKuuu默认和手动/CN直连回归保持。

最初DOMAIN-SUFFIX,cn,DIRECT在本地HTTP代理保留Mixed.Example.CN大小写时落入MATCH。核对目标核心DomainSuffix/DomainRegex源码后改用单条DOMAIN-REGEX,(?i)[.]cn[.]?$,DIRECT；最终测试覆盖该大小写情形及末尾DNS根点。未改核心或其他规则来绕过此测试。

## 范围与源同步验证

与v1.0.10候选比较，只允许新增上述.cn规则和同步当前main已维护的Manual-Direct数据。除去新规则后，规则列表逐项同序一致；五组、所有提供商语义、本地模板字节、DNS及固定ISP相同。手动源和正式滚动与origin/main一致，旧v1.0.10和已发布快照未修改。

现有永久源同步器按Manual-Direct块到rules!边界替换。候选把Manual-Direct序列化为最后一个提供商，避免下一次日常同步截断俄罗斯提供商；回归验证空列表、增删及重复项替换后俄罗斯和.cn规则均保留。未修改永久生成器、其校验或流程A/B，不给手动规则清单/数量/源哈希加约束。

main已知既有手动数据更新合入到11be737；候选继承v1.0.10基线4bf4f572，历史文件保持。计数仅描述本次测试，不作为配置硬约束。

```text
python -m unittest discover -s scripts -p "test_*.py"
python scripts/validate_repository.py --base-ref origin/main
python scripts/verify_dual_subscription_native.py --version 1.0.11 --core <core> --ruby <ruby> --official-yaml <YAML.rb> --russia-rules <category-ru.mrs> --report <temp-report.json>
git diff --check
```

## 实机证据边界

ENVIRONMENT.json为pending。v1.0.9设备资料只作目标参考，不能复用为v1.0.11通过证明。真实.cn网站可达、HTTPS检测、各平台登录/播放、真实俄罗斯出口、模块加载及完整回退仍待用户手动测试。页面非.cn子请求按原规则，没有域名的纯IP请求继续原IP规则；旧连接须重新建立才能验证新规则。开发者不操作路由器，正式滚动仍v1.0.9，不发布stable。
