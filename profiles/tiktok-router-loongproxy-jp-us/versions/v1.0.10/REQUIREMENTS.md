# tiktok-router-loongproxy-jp-us v1.0.10 需求合同

状态：**candidate，待实机验证**。2026-12-04用户要求在已验收v1.0.9基础上增加俄罗斯策略组及俄罗斯域名分流。不复用v1.0.9业务验收，不更新正式滚动入口。

- R1：新增显式策略组“俄罗斯”，仅使用命名提供商dual-ikuuu中名称包含俄罗斯旗帜、俄罗斯/俄羅斯、Россия/Russia、Moscow/Москва/莫斯科、圣彼得堡/Санкт-Петербург或有边界的RU国家代码的节点。兼容前缀、空格和后续编号，不固定数量；名称不能证明真实出口地理位置，任意改名仍可能需要维护筛选。
- R2：俄罗斯组复制v1.0.9“ikuuu-默认代理”的单层fallback参数：过滤后的订阅顺序优先，故障向后，前序恢复后回切。每60秒、5000毫秒、HTTPS gstatic generate_204、期望204、lazy:false。不统计历史稳定性，不因后序延迟更低而改选，不承诺无抖动或已有连接无缝迁移。
- R3：云模块仅将dual-ikuuu.filter扩展为原日本范围加俄罗斯范围；日本首跳/默认代理仍有独立日本筛选。保留原本地模板字节、URL/缓存/周期/检测/IK:前缀和全部ISP字段。不向良心云、日本或DIRECT兜底。空组empty-fallback:REJECT；全部实际节点失败时原生fallback仍可能报告首个失败节点。
- R4：域名采用内联ru-critical加自动更新的ru-services。内联覆盖.ru、.рф（ASCII xn--p1ai）、ozon.com、ozonusercontent.com、vk.com、userapi.com的主域和子域；另使用MetaCubeX编译的v2fly俄罗斯服务分类，覆盖Ozon、VK、Yandex、Mail.ru、Wildberries、Avito、Gosuslugi及俄罗斯影音服务等。seller.ozon.com明确走俄罗斯，来源见RULE_SOURCES.json。
- R5：俄罗斯两条规则位于TikTok专用规则及紧邻REJECT之后、既有流媒体/默认规则之前，每条排除Manual-Direct、CN域名及已解析CN IP。私网仍最前。俄罗斯平台若同时属于其他媒体分类则走俄罗斯；TikTok只经日本首跳与原Loongproxy美国ISP。
- R6：新远程域名提供商经ikuuu-默认代理获取，每86400秒更新，避免初始化循环。内联保底不依赖此下载；首次远程规则下载失败仍可能阻止核心就绪，须实机验证可下载，不宣称内联能保证远程提供商失效时核心启动。
- R7：不按俄罗斯IP段兜底，不把所有俄语网站或共享CDN归入俄罗斯。上游包含历史.su及部分俄语顶级域和国际域名，是维护者分类而非法律归属证明。无法穷尽所有非俄国后缀域名，未收录仍按原规则；不因俄语使用而整站迁移Telegram。
- R8：原四组定义、固定ISP、TikTok UDP保护、DNS、IPv6/TUN/QUIC及插件开关、良心云节点/排序、GLOBAL手动且不定时检测保持。原规则仅插入两条，内部顺序不变。rules/manual-direct.yaml原字节不改；复制当前源内容、顺序及重复项，不固定清单/数量/源哈希。
- R9：仅[YAML]覆写，不安装依赖/服务，不引入独立控制器或面板改造，不操作路由器。凭据仅留用户本地。正式版仍v1.0.9；候选经用户实机、日志及回退验收后才能发布并同步原滚动入口。已发布目录/标签/Release及永久流程A/B不变。
- R10：本地验证包含官方YAML.overwrite合并、真实Mihomo核心解析、JP/RU及两机场隔离、真实俄罗斯MRS匹配、Ozon/VK与域名边界、手动/CN直连、原TikTok链、俄罗斯故障/恢复及无跨组兜底。合成结果和实机结果分别记录。

## 继承与验收

继承v1.0.9合同D1–D13/F1–F4的原业务行为，以上明确新增范围优先。五个显式组：TikTok首跳、Tiktok美国出口测速、良心云-日本专线流媒体、ikuuu-默认代理、俄罗斯；GLOBAL仍由核心生成。

实机需确认俄罗斯组有正确iKuuu节点及实际俄罗斯出口，Ozon买家/seller.ozon.com、VK业务正常；TikTok播放、良心云、普通代理、国内及手动直连正常。用户可控条件下验证俄罗斯故障与恢复，未测则注明；关闭面板仍有新检测。最后完整恢复v1.0.9配对模块并重启确认业务恢复。记录本候选脱敏日志、模块顺序与业务/回退结论，验收前保持candidate。

## 依据

- [OpenClash官方指南](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/SKILL.md)及[覆写格式与合并顺序](https://raw.githubusercontent.com/vernesong/OpenClash/dev/.github/skills/openclash-user-guide/16-overwrite-module-format.md)。
- [Mihomo fallback](https://wiki.metacubex.one/config/proxy-groups/fallback/)与[目标核心对应源码](https://github.com/MetaCubeX/mihomo/blob/bc76c1398c6e70089367a30169d0df7c7f77c42d/adapter/outboundgroup/fallback.go)。
- [IANA .ru](https://www.iana.org/domains/root/db/ru.html)、[IANA .рф](https://www.iana.org/domains/root/db/xn--p1ai.html)、[俄罗斯分类源](https://github.com/v2fly/domain-list-community/blob/dbc72aba07463d0fa61f5767079969983d7cd80f/data/category-ru)。
