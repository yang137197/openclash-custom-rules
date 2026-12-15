# tiktok-router-loongproxy-jp-us v1.0.11 需求合同

状态：**candidate，待实机验证**。2026-12-14用户授权“所有.cn域名直连加入下一候选，其他分流规则和TikTok链路保持不变，完成本地验证后给覆写地址测试”。同一方案沿v1.0.10递增，正式滚动仍v1.0.9。

- C1：在原局域网/私网直连规则之后、首条TikTok业务规则之前，仅插入一条DOMAIN-REGEX,(?i)[.]cn[.]?$,DIRECT。匹配所有核心可识别的.cn目标，包括多级子域及.com.cn/.net.cn；不依赖CN分类收录或解析IP是否属CN，不使用关键词匹配，不扩展到.cn以外的后缀。采用不区分大小写的正则后缀并兼容末尾DNS根点，覆盖.CN及example.cn.；本地核心实测普通DOMAIN-SUFFIX在HTTP代理保留大写域名时会漏匹配，因此不沿用该实现。
- C2：.cn直连优先于后续所有业务分类。即使某.cn目标同时属于Google、媒体或俄罗斯分类，仍直连；已识别为.cn的TikTok分类目标同样按本次后缀策略直连。原非.cn TikTok专用规则、紧邻REJECT、udp:false及日本首跳→Loongproxy美国ISP链路保持不变，不新增备用出口。
- C3：继承[v1.0.10俄罗斯候选合同](../v1.0.10/REQUIREMENTS.md)的全部其他分流与组定义；俄罗斯、良心云、iKuuu默认及首跳的来源、筛选、fallback顺序、故障/恢复行为和检测参数均不变。五个显式组及GLOBAL边界不变；原规则列表删去新增.cn条目后须与v1.0.10逐项同序相同。
- C4：rules/manual-direct.yaml不修改，候选采用当前main已维护源的内容、顺序及重复项。本次合入main的既有手动数据更新，不能带回v1.0.10创建时旧清单；不锁定条数、域名清单或源哈希。Manual-Direct序列化为rule-providers最后一个块，以兼容既有流程A生成器，保证日后手动源同步不会截断俄罗斯提供商；其余提供商语义不变，流程A/B不改。
- C5：本地凭据模板与v1.0.10/v1.0.9逐字节相同，可继续用原已填写模块。DNS、IPv6/TUN/QUIC、运行模式、UCI及插件设置均不改；不安装依赖或服务、不用控制器、不定制面板、不操作路由器。真实订阅/ISP认证/面板密钥仅留用户本地。
- C6：完成官方OpenClash YAML.overwrite合并、真实Mihomo核心解析和回环分流验证。覆盖未收录.cn、多级/.com.cn/IDNA/大小写、与业务分类重叠、相似非.cn不误直连；回归原TikTok链、俄罗斯/Ozon/VK、媒体、默认及手动/CN直连。范围检查拒绝除C1与当前手动数据同步外的运行差异；验证未来手动源增删/空列表/重复项不会丢失俄罗斯或.cn规则。
- C7：保持candidate，不能复用v1.0.9或v1.0.10实机证明。用户手动测试原先落日本的.cn新连接，核对命中DOMAIN-REGEX,(?i)[.]cn[.]?$及DIRECT，检查原业务和完整回退，提供本版脱敏日志/模块顺序后再验收发布。发布前不改main滚动和已发布目录、标签、Release；候选测试用固定提交地址。

## 使用范围与待验项

域名规则作用于每条连接实际目标；.cn网页加载.com等外部资源时仍按原分流。没有域名信息的纯IP连接继续原IP规则，不从页面地址推断。此候选并未确诊此前设备上.cn进入默认组的全部原因。

实机依次确认：原先异常.cn新连接命中新规则、普通代理/俄罗斯Ozon和VK/良心云/国内及手动直连/TikTok播放正常；恢复备份原配对模块并重启后业务正常。已存在连接不会因新规则自动重新分流；测试应建立新连接。真实出口位置、平台播放/登录和HTTPS健康检测仍待本设备验证。

## 来源

- [OpenClash用户指南](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/SKILL.md)、[16-overwrite-module-format.md](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/16-overwrite-module-format.md) §16.1与§16.2.3：合并顺序、数组替换与重启生效。
- [Mihomo域名后缀与优先级](https://wiki.metacubex.one/config/rules/)及[目标核心对应DomainSuffix源码](https://github.com/MetaCubeX/mihomo/blob/bc76c1398c6e70089367a30169d0df7c7f77c42d/rules/common/domain_suffix.go)。
- 俄罗斯服务上游、运行更新URL及已固定的本地MRS验证快照继续见[上一候选RULE_SOURCES.json](../v1.0.10/RULE_SOURCES.json)，本次不重新采集或改变该分类。

实现补充：[DomainRegex核心源码](https://github.com/MetaCubeX/mihomo/blob/bc76c1398c6e70089367a30169d0df7c7f77c42d/rules/common/domain_regex.go)支持正则匹配；只新增上述单条后缀规则，不修改核心。
