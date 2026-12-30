# 广告规则库（ad-rules）

一个可订阅、可自动更新的中文广告域名拦截库。产物是标准 Clash 规则行（`DOMAIN-SUFFIX,<域名>,REJECT`），可直接给 Clash / mihomo / 小猫咪等内核用。

## 订阅地址

| 产物 | 用途 | 地址 |
|---|---|---|
| `dist/ad-rules.txt` | 精选库，纯人工整理，条数少但每条都验证过 | `https://raw.githubusercontent.com/<账号>/<仓库>/main/dist/ad-rules.txt` |
| `dist/ad-rules-online.txt` | 精选库 + 第三方广告列表合并（万条级） | `https://cdn.jsdelivr.net/gh/<账号>/<仓库>@main/dist/ad-rules-online.txt` |

国内访问 raw 不稳时，把 `raw.githubusercontent.com/<账号>/<仓库>/main` 换成 `cdn.jsdelivr.net/gh/<账号>/<仓库>@main`。

## 自动维护模型

- **每天 10:17（北京）** GitHub Actions 跑一次：重建精选库 → 拉取第三方列表合并 → 产物有变化就自动提交（提交人 `ad-rules-bot`）。
- **改规则**只需改 `rules/*.txt` 并 push，CI 立刻重建；也可以本地 `python build.py --add <域名>` 追加后 push。
- CI 的校验入口：`python build.py --check`（产物与 `dist` 不一致会 exit 1，可用于 PR 卡口）。

## 目录

```
rules/
  00-国内SDK.txt          腾讯优量汇/广点通、字节穿山甲/GroMore、百度联盟、阿里妈妈、快手、华为、OPPO
  01-聚合与竞价.txt        TopOn(anythink)、TradPlus、Sigmob、Mintegral、AdView、BridgeOOS、shenshiads、statisticslinks
  02-系统与厂商.txt        三星安装器推荐位、小米/华为/OPPO 系统广告与统计
  03-酷安专项（说明）.txt   只写结论不放域名——酷安广告与内容同域，域名层无解
core-domains.txt          App 内置清单快照，仅用于去重（避免同一域名下发两次）
build.py                  校验 → 去重 → 生成产物
dist/                     产物，勿手改
```

## 用法

```bash
python build.py                  # 生成 dist/ad-rules.txt
python build.py --add xx.com     # 追加域名到 00-国内SDK.txt 并重建
python build.py --fetch          # 额外生成 dist/ad-rules-online.txt
python build.py --check          # 只校验，与 dist 不一致时 exit 1
```

## 收录原则

只收「纯广告 / 纯上报」域名。**不进清单**：

- App 主接口（如 `api.coolapk.com`、`acs.m.taobao.com`）——拦了 App 白屏
- 推送通道（友盟 `umeng.com`、FCM、厂商 push）——拦了收不到消息
- 图片 / CDN / 支付网关

判断标准一条：这个域名只服务广告 SDK 吗？是就收，不确定就不收。

## 授权

精选库 MIT；合并清单含第三方数据，再分发请保留 `NOTICE.md` 里的署名。
