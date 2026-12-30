#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
广告规则库构建脚本
用法：
  python build.py                  # 生成 dist/ad-rules.txt（精选库）
  python build.py --add xxx.com    # 追加域名到 00-国内SDK.txt 末尾并重建
  python build.py --fetch          # 额外生成 dist/ad-rules-online.txt（精选库 + 第三方广告列表合并）
  python build.py --check          # 只校验不落盘；产物与 dist 不一致时 exit 1（给 CI 用）
  python build.py --no-core        # 不去重 Core.java（在仓库里跑时没有源码，用这个）
规则：
  1. rules/*.txt 每行一个域名，可带 *. 通配；# 注释、空行忽略
  2. 默认与 Core.java 里 AD_DOMAINS 去重（只有在本地小猫咪工程目录旁边才有意义）
  3. 输出 dist/ad-rules.txt：带版本头 + 按文件分组的 DOMAIN-SUFFIX 规则行
"""
import os, re, sys, glob, datetime, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
CORE_JAVA = os.path.join(os.path.expanduser("~"), "Desktop", "小猫咪",
                         "app", "src", "main", "java", "com", "xiaomaomi", "vpn", "Core.java")
OUT = os.path.join(ROOT, "dist", "ad-rules.txt")
OUT_FULL = os.path.join(ROOT, "dist", "ad-rules-online.txt")

DOMAIN_RE = re.compile(
    r"^\*?\.?[a-z0-9][a-z0-9.\-]{1,80}\."
    r"(com|cn|net|io|org|tv|cc|xyz|top|site|me|mobi|app|info|link|live|pro|cloud|vip|biz|co|so|gg|"
    r"online|shop|store|tech|dev|fun|host|icu|kr|jp|us|uk|hk|tw|sg|ru|de|fr|id|my|th|vn|ph|in|"
    r"asia|club|win|space|website|network|digital|studio|media|group|today|life|world|zone|run)$")

# 第三方聚合源（与小猫咪 Core.java 的 RULESET_SOURCES 同源，仅用于 --fetch）
MIRRORS = [
    "https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@master/Clash/%s",
    "https://gh-proxy.com/https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/%s",
    "https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/%s",
]
FETCH_LISTS = ["BanAD.list", "BanProgramAD.list", "BanEasyListChina.list"]


CORE_SNAPSHOT = os.path.join(ROOT, "core-domains.txt")  # 仓库内快照，CI 用它去重（没有源码环境时）


def core_domains(use_core=True):
    """从 Core.java 的 AD_DOMAINS（或仓库内 core-domains.txt 快照）取已内置域名，用于去重"""
    out = set()
    if not use_core:
        return out
    if not os.path.exists(CORE_JAVA):
        if os.path.exists(CORE_SNAPSHOT):
            for line in open(CORE_SNAPSHOT, encoding="utf-8"):
                line = line.strip()
                if line and not line.startswith("#"):
                    out.add(line.lower())
        return out
    txt = open(CORE_JAVA, encoding="utf-8", errors="ignore").read()
    m = re.search(r"AD_DOMAINS\s*=\s*\{(.*?)\};", txt, re.S)
    if not m:
        return out
    for q in re.findall(r'"([^"]+)"', m.group(1)):
        out.add(q.strip().lower())
    return out


def collect(skip):
    groups, seen, bad = [], set(), []
    for path in sorted(glob.glob(os.path.join(ROOT, "rules", "*.txt"))):
        items = []
        for raw in open(path, encoding="utf-8"):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            d = line.lower().lstrip("*").lstrip(".")
            if not DOMAIN_RE.match(d):
                bad.append((os.path.basename(path), line))
                continue
            if d in skip or d in seen:
                continue
            seen.add(d)
            items.append(d)
        if items:
            groups.append((os.path.basename(path), items))
    return groups, bad


def render(groups, skip, extra_header=None):
    total = sum(len(i) for _, i in groups)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "# 自维护广告规则库 —— 由 build.py 生成，勿手改",
        "# 生成时间：%s   规则条数：%d" % (now, total),
    ]
    if skip:
        lines.append("# 已与 Core.java 内置清单去重（跳过内置条目 %d 条）" % len(skip))
    if extra_header:
        lines.extend(extra_header)
    lines.append("")
    for name, items in groups:
        lines.append("# ---- %s ----" % name)
        for d in items:
            lines.append("DOMAIN-SUFFIX,%s,REJECT" % d)
        lines.append("")
    return "\n".join(lines), total


def fetch_online():
    """拉取第三方广告列表，返回 (域名集合, 每个源的条数)"""
    doms, stats = set(), {}
    for name in FETCH_LISTS:
        got = None
        for tpl in MIRRORS:
            try:
                req = urllib.request.Request(tpl % name, headers={"User-Agent": "ad-rules-build/1.0"})
                got = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
                break
            except Exception:
                continue
        if not got:
            print("  [拉取失败] %s" % name)
            continue
        n = 0
        for line in got.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split(",")]
            if len(parts) >= 2 and parts[0].upper() in ("DOMAIN-SUFFIX", "DOMAIN"):
                d = parts[1].lower().lstrip("*").lstrip(".")
                if DOMAIN_RE.match(d) and d not in doms:
                    doms.add(d)
                    n += 1
        stats[name] = n
        print("  [已拉取] %s -> %d 条" % (name, n))
    return doms, stats


def main():
    args = sys.argv[1:]
    use_core = "--no-core" not in args
    do_fetch = "--fetch" in args
    do_check = "--check" in args

    if len(args) >= 2 and args[0] == "--add":
        tgt = os.path.join(ROOT, "rules", "00-国内SDK.txt")
        with open(tgt, "a", encoding="utf-8", newline="\n") as f:
            f.write(args[1].strip().lower() + "\n")
        print("已追加到 00-国内SDK.txt：%s" % args[1])

    skip = core_domains(use_core)
    groups, bad = collect(skip)
    text, total = render(groups, skip)

    if do_check:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        same = old.split("\n", 3)[-1] == text.split("\n", 3)[-1]  # 忽略时间头
        print("条数：%d（分组 %d 个）%s" % (total, len(groups), "一致" if same else "与 dist 不一致"))
        for f, l in bad:
            print("  [跳过非法行] %s: %s" % (f, l))
        sys.exit(0 if same else 1)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8", newline="\n").write(text)
    print("规则库已生成：%s" % OUT)
    print("条数：%d（分组 %d 个，跳过内置重复 %d 条）" % (total, len(groups), len(skip)))
    for f, l in bad:
        print("  [跳过非法行] %s: %s" % (f, l))

    if do_fetch:
        print("开始合并第三方广告列表 …")
        doms, stats = fetch_online()
        merged = sorted(doms | {d for _, i in groups for d in i})
        hdr = ["# 第三方聚合：ACL4SSR / EasyListChina 系广告列表，署名见 NOTICE.md",
               "# 合并条数：%d（含精选库）" % len(merged)]
        for k, v in stats.items():
            hdr.append("#   %s -> %d" % (k, v))
        text2, n2 = render([("合并清单", merged)], set(), hdr)
        open(OUT_FULL, "w", encoding="utf-8", newline="\n").write(text2)
        print("合并产物：%s（%d 条）" % (OUT_FULL, n2))


if __name__ == "__main__":
    main()
