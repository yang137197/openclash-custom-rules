# tiktok-router-loongproxy-jp-us v1.0.11 候选应用与回退

状态：**candidate，待实机验证**。继承v1.0.10俄罗斯候选，本次新增全部可识别.cn目标直连；其他分流及TikTok链路不变，手动直连清单同步当前main源。开发者不操作路由器。ENVIRONMENT.json待验，旧版设备日志只作目标参考。

## 当前下一步及用户手动应用

先备份当前可用完整云内容、URL、匹配路径、启用状态和排序，私下保存已填写本地模块，不发送凭据。

1. 在OpenClash运行状态页顶部“覆写模块”，将唯一完整云订阅改为对应提交的v1.0.11候选固定URL并更新。路径为profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.11/openclash-overwrite.conf。main仍为v1.0.9，不能用它代替候选。
2. 原已填本地模块继续用，无需重填凭据；候选本地模板与v1.0.9字节相同。两模块匹配同一配置完整路径，云在本地上方，官方合并时云后执行，才可仅覆盖dual-ikuuu.filter并保留订阅字段。仅启用这一套云/本地，关闭其他测试云模块。
3. 统一重启OpenClash。检查俄罗斯为fallback、仅iKuuu俄罗斯相关节点；原首跳/默认仍只含日本Z数字IEPL。以实际类型与来源判断，勿手动固定自动fallback节点。
4. 先用原来落日本的.cn域名新建连接，确认命中DOMAIN-REGEX,(?i)[.]cn[.]?$并使用DIRECT；域名应显示为真实.cn目标，不以页面主域名判断所有子请求。再测试www.ozon.ru、seller.ozon.com、VK，查看连接是否命中俄罗斯，并核实实际出口地区。再测TikTok播放、良心云、普通代理与直连。俄罗斯组没有节点时停止，不借日本或DIRECT兜底。
5. 关闭面板后检查新检测；故障/恢复只在用户可控条件测试，不运行自动故障注入。204不证明带宽、解锁或账号登录。
6. 做下述完整回退，提供本候选脱敏日志及业务结论再决定发布。按指南“运行日志 → 调试日志 → 生成日志”，遮盖订阅、全部代理/ISP认证和面板密钥；原始日志不入仓。

## OpenClash 设置建议

保留原正式版建议。不写UCI，不改现有稳定开关；下表供新安装或恢复默认核对，路径在“服务→OpenClash”下，依据官方指南08/09/10/11和原正式版基线。

| 页面 | 设置 | 建议与条件 |
|---|---|---|
| 插件设置→模式设置 | 运行/代理模式 | 原基线Fake-IP增强、规则模式；本候选不改已有TUN/混合模式 |
| 同上 | UDP转发 | 沿用实际值；ISP udp:false不变 |
| 同上 | 旁路网关兼容 | 主路由/回程正常建议关闭，只按回程证据调整 |
| 插件设置→流量控制 | 路由器本机代理 | 原建议开启；显式DIRECT拉订阅需单独验证 |
| 同上 | 绕过指定区域IPv4 | 原基线大陆，数据源MetaCubeX cn.mrs；不改 |
| 同上 | 禁用QUIC | 原建议开启；沿用实际值 |
| 同上 | 绕过服务器地址/仅允许内网访问 | 原建议开启；沿用基线 |
| 同上 | 仅允许常用端口 | 原建议关闭；沿用基线 |
| 插件设置→IPv6设置 | IPv6代理/DNS/区域绕过 | 原建议关闭；不因候选改现状，不宣称全网IPv6关闭 |
| 插件设置→DNS设置 | 本地DNS劫持 | 原基线Dnsmasq转发；客户端使用路由器DNS |
| 覆写设置→DNS设置 | 自定义上游/遵守路由规则/Fake-IP持久化 | 原基线开启；云解析器结构不变 |
| 同上 | 附加上游/追加默认DNS/Fallback | 原基线关闭，由完整云模块管理 |
| 同上 | 自定义Fake-IP-Filter | 原基线开启、rule模式，保留TikTok/Google优先Fake-IP |
| 覆写设置→Meta设置 | 嗅探/纯IP嗅探/进程查找 | 原基线前两项开启、进程查找off |
| 覆写设置→规则设置 | 仅代理命中规则/额外本地规则 | 原基线关闭；已有额外规则需核对优先级 |
| 插件设置→GEO数据库/大陆白名单订阅 | GeoSite/GeoIP/CN provider | 保持可用；保留private/tiktok/google/CN和Telegram依赖 |

五组及提供商60秒/5秒/期望204/lazy:false；GLOBAL不定时检测。俄罗斯域名源每86400秒更新，经ikuuu-默认代理获取，首次下载须实机验证。不新增依赖、服务或核心升级。

最近v1.0.9日志参考：OpenClash0.48.002、alpha-gbc76c13、OpenWrt24.10.2/x86_64、N6005、内核6.12.38；fake-ip/rule、禁用QUIC开启；IPv6代理/Mix及区域绕过开启，偏离原建议关闭，核心/DNS ipv6:false、TUN system开启。本版尚无实机日志，不能据此宣称已验证兼容。

## 完整回退

1. 关闭候选完整云，恢复备份的原云内容/固定URL、匹配路径和原排序，保留一套原已填本地模块。
2. 统一重启，重新合并恢复备份版本的完整规则；回退v1.0.10时俄罗斯规则保留、.cn兜底去除；回退v1.0.9时恢复原四组和日本提供商筛选；不能只关云而留下未配对本地节点引用。
3. 确认普通代理、TikTok播放、良心云和直连恢复。失败即保存脱敏日志，暂停连续试错。

v1.0.9固定回退地址：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/tiktok-router-loongproxy-jp-us-v1.0.9/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.9/openclash-overwrite.conf

原正式滚动地址保持，候选验收前不更新：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/main/profiles/tiktok-router-loongproxy-jp-us/overwrite/openclash-overwrite.conf

## .cn规则范围

DOMAIN-REGEX,(?i)[.]cn[.]?$,DIRECT位于全部原局域网直连之后、TikTok/俄罗斯/流媒体及默认代理之前。覆盖.cn各级子域含.com.cn，不依赖CN分类或CN IP；不是关键词匹配。页面加载的非.cn资源仍按原规则。核心没有域名信息的纯IP连接继续原IP规则，不按网页地址猜测。策略组、ISP、检测参数和DNS/插件设置不变。

上一俄罗斯候选固定云（可作为已保存原版本的回退参考）：

https://raw.githubusercontent.com/yang137197/openclash-custom-rules/4bf4f572e15a047e4d051307bd8dc289118b58de/profiles/tiktok-router-loongproxy-jp-us/versions/v1.0.10/openclash-overwrite.conf

大小写说明：实际规则为DOMAIN-REGEX,(?i)[.]cn[.]?$,DIRECT，覆盖.cn/.CN和域名末尾DNS根点。连接日志应显示DomainRegex匹配该表达式并使用DIRECT；不再以DomainSuffix(cn)作为本版验收标签。
