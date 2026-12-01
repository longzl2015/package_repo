#!/usr/bin/env python3
"""从 stdin 读取上游 deepseek-harness 的 tag 列表，按 semver 规则输出最新的一个。

用法: git ls-remote --tags --refs ... | python3 latest_upstream_tag.py
"""
import re
import sys

PREFIX = "dsh-v"


def parse(tag: str):
    """把 `dsh-v0.2.3-alpha.3` 解析成可比较的 key，不符合 semver 的返回 None。

    semver 规则要点:
    - 预发布版本 < 正式版本 (0.2.3-alpha.1 < 0.2.3)
    - 预发布按点分段比较, 数字段 < 字母段, 段多的大
      (0.2.3-alpha < 0.2.3-alpha.1 < 0.2.3-beta < 0.2.3)
    """
    if not tag.startswith(PREFIX):
        return None
    m = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:-(.+))?$", tag[len(PREFIX):])
    if not m:
        return None
    base = tuple(int(x) for x in m.groups()[:3])
    pre = m.group(4)
    if pre is None:
        return (base, 1, ())
    segs = tuple(
        (0, int(s), "") if s.isdigit() else (1, 0, s)
        for s in pre.split(".")
    )
    return (base, 0, segs)


def main() -> None:
    tags = [t.strip() for t in sys.stdin if t.strip()]
    scored = [(parse(t), t) for t in tags]
    scored = [(k, t) for k, t in scored if k is not None]
    if not scored:
        sys.exit("未找到任何形如 dsh-v* 的合法 semver tag")
    scored.sort()
    print(scored[-1][1])


if __name__ == "__main__":
    main()
