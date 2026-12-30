# 来源与署名

本仓库有两份产物，来源不同，授权也不同：

## dist/ad-rules.txt —— 精选库（本仓库自有）

全部由本仓库 `rules/*.txt` 人工整理，域名来自对真实 APK 的反编译扫描（酷安、穿山甲/优量汇聚合 SDK 等）与厂商公开文档。
版权归本仓库，按 MIT 授权。

## dist/ad-rules-online.txt —— 合并清单（含第三方）

除精选库外，`build.py --fetch` 会拉取并合并以下第三方广告列表，仅做格式归一（`DOMAIN-SUFFIX,<域名>,REJECT`）与去重，不修改原始判定：

- ACL4SSR —— <https://github.com/ACL4SSR/ACL4SSR>（`Clash/AdBlock/BanAD.list`、`BanProgramAD.list`、`BanEasyListChina.list`）
- EasyList China —— <https://github.com/easylist/easylistchina>
- Adblock Plus / EasyList —— <https://easylist.to/>

这些上游数据遵循其各自授权（EasyList 系为 CC BY-SA 3.0 / GPLv3 双授权，ACL4SSR 为其整理版）。
**如需再分发合并清单，请保留本文件与上述署名。** 只使用精选库则不受此限制。

## 免责

清单仅用于个人设备上的广告域名拦截，命中可能导致对应 App 的广告模块报错或功能降级，请自行评估。
