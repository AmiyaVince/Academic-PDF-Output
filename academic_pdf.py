#!/usr/bin/env python3
"""
Academic PDF Output — 从学术 Markdown 生成排版精美的 PDF

用法:
    python3 academic_pdf.py                    交互模式
    python3 academic_pdf.py --all              输出全部内容
    python3 academic_pdf.py --items "2.1,3.3"  指定条目编号
    python3 academic_pdf.py --chapters "1-3"   指定章节范围

依赖: pandoc (~/bin/pandoc) + BasicTeX + ctex
"""

import re, os, subprocess, sys, argparse
from pathlib import Path

# ══════════════════════════════════════════════
#  项目配置（适配不同教材时修改这里）
# ══════════════════════════════════════════════

BASE = Path(__file__).parent.parent / "解析结果"
OUTPUT_DIR = BASE / "习题集"
TEMPLATE = Path(__file__).parent / "ctex-template.tex"
PANDOC = os.path.expanduser("~/bin/pandoc")
XELATEX_PATH = "/Library/TeX/texbin"

# Markdown 源：{名称: (md路径, images目录)}
SOURCE_DIRS = [
    ("上册-电工技术", BASE / "电工学-上册-电工技术/电工学-上册-电工技术.md",
                       BASE / "电工学-上册-电工技术/images"),
    ("下册-电子技术", BASE / "电工学-下册-电子技术/电工学-下册-电子技术.md",
                       BASE / "电工学-下册-电子技术/images"),
]

# 排版参数
IMG_WIDTH = "40%"        # 图片最大宽度
ITEM_SPACING = "5cm"     # 条目间距（习题作答区用 5cm，论文用 0pt）
TITLE = "学术资料"        # PDF 标题

# ══════════════════════════════════════════════
#  图片文件名映射（MinerU 会给图片加分页前缀）
# ══════════════════════════════════════════════

def build_image_map(images_dir):
    """扫描 images/ 建立 hash.jpg → 前缀_hash.jpg 的映射"""
    m = {}
    if not images_dir.exists(): return m
    for f in images_dir.iterdir():
        if f.suffix.lower() in ('.jpg','.jpeg','.png','.gif'):
            name = f.name
            # 文件名格式: 001-200_<hash>.jpg → 提取 hash 部分
            if '_' in name and '-' in name.split('_')[0]:
                m[name.split('_', 1)[1]] = name
            else:
                m[name] = name
    return m

# ══════════════════════════════════════════════
#  内容提取引擎
# ══════════════════════════════════════════════

def extract_sections(md_path, img_dir):
    """
    从单个 Markdown 中提取所有编号段落的边界和层级。
    返回: [{"id": "2.1.3", "chapter": "第2章 xxx", "lines": [...], "level": 2}, ...]
    """
    img_map = build_image_map(img_dir)
    lines = open(md_path, encoding="utf-8").read().splitlines()

    # 识别章节边界
    chapter_starts = []
    for i, line in enumerate(lines):
        s = line.strip()
        if re.match(r'^#{1,2}\s+(第[一二三四五六七八九十\d]+章)\s', s):
            chapter_starts.append((i, re.match(r'^#{1,2}\s+(第[一二三四五六七八九十\d]+章)\s*(.*)', s).group(2).strip()))
        elif re.match(r'^#{1,2}\s*\d+\.\d+\.\d+\s', s):
            chapter_starts.append((i, None))  # 无章节标记的条目

    # 提取所有编号条目
    items = []
    current_chapter = "前言"
    current_section = None

    for i, line in enumerate(lines):
        s = line.strip()
        # 章节标题
        ch_m = re.match(r'^#{1,2}\s+(第[一二三四五六七八九十\d]+章)\s*(.*)', s)
        if ch_m:
            current_chapter = ch_m.group(2).strip() or ch_m.group(1)
            continue
        # 二级标题（如 ## 习题, ## A 选择题）
        if re.match(r'^#{2,3}\s+[ABC]\s*选[择题]|^#{2,3}\s+习题', s):
            current_section = s.lstrip('#').strip()
            continue
        if re.match(r'^[BC]\s*(基本题|拓宽题)', s):
            current_section = s.strip()
            continue

        # 编号条目: "2.1.3 xxx"
        item_m = re.match(r'^(\d+\.\d+\.\d+|\d+\.\d+|\d+)\s+(.*)', s)
        if item_m:
            item_id = item_m.group(1)
            if not item_m.group(2).strip(): continue
            content_lines = [item_m.group(2).strip()]
            # 收集后续行（选项、图片、跨行文本）
            for j in range(i+1, len(lines)):
                ns = lines[j].strip()
                # 遇到下一个条目或空标题则停止
                if re.match(r'^(\d+\.\d+\.\d+|\d+\.\d+|\d+)\s+\S', ns): break
                if re.match(r'^#{1,3}\s', ns) and not ns.startswith('#'): break
                if not ns: break  # 空行停止连续收集
                # 处理图片
                img_m = re.match(r'^!\[.*\]\((images/[^)]+)\)', ns)
                if img_m:
                    fn = Path(img_m.group(1)).name
                    real = img_map.get(fn, fn)
                    content_lines.append(f"![]({real}){{width={IMG_WIDTH}}}")
                else:
                    content_lines.append(ns)
            items.append({
                "id": item_id,
                "chapter": current_chapter,
                "section": current_section or "",
                "content": "\n".join(content_lines)
            })
    return items

# ══════════════════════════════════════════════
#  Markdown 生成
# ══════════════════════════════════════════════

def build_markdown(items, title=TITLE, subtitle=""):
    """将条目列表组装为 pandoc 兼容的 Markdown"""
    chapters = {}
    for it in items:
        ch = it["chapter"]
        chapters.setdefault(ch, []).append(it)

    lines = [
        "---", f"title: {title}", "lang: zh-CN", "toc: true", "---",
        "", f"# {title}", ""
    ]
    if subtitle: lines.extend([subtitle, ""])
    lines.append(f"共 {len(chapters)} 个章节，{len(items)} 个条目。\n")

    for ch_name, ch_items in chapters.items():
        lines.append("\\newpage")
        lines.append(f"# {ch_name}\n")
        for it in ch_items:
            lines.append(f"\\nopagebreak[4]")
            label = f"（{it['section']}）" if it.get("section") else ""
            lines.append(f"**{it['id']}** {label}  {it['content']}\n")
            lines.append(f"\\vspace{{{ITEM_SPACING}}}\n")
    return "\n".join(lines)

# ══════════════════════════════════════════════
#  PDF 编译
# ══════════════════════════════════════════════

def compile_pdf(md_path, pdf_path):
    env = os.environ.copy()
    env["PATH"] = f"{XELATEX_PATH}:{os.path.expanduser('~/bin')}:{env.get('PATH','')}"
    cmd = [
        PANDOC, str(md_path), "--pdf-engine=xelatex",
        f"--template={TEMPLATE}", "-V", "geometry:margin=2.5cm",
        "--toc", "--toc-depth=2", "-o", str(pdf_path),
        "--pdf-engine-opt=-interaction=nonstopmode"
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=str(BASE))
    ok = r.returncode == 0
    return ok, r.stderr.strip() if not ok else ""

# ══════════════════════════════════════════════
#  命令处理
# ══════════════════════════════════════════════

def do_all():
    """输出全部内容"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, md_path, img_dir in SOURCE_DIRS:
        if not md_path.exists():
            print(f"⚠️  跳过不存在的文件: {md_path}"); continue
        print(f"📖 {name}")
        items = extract_sections(md_path, img_dir)
        print(f"   → {len(items)} 个条目")
        md = build_markdown(items, title=name)
        mp = OUTPUT_DIR / f"{name}.md"; mp.write_text(md, encoding="utf-8")
        pp = OUTPUT_DIR / f"{name}.pdf"
        ok, err = compile_pdf(mp, pp)
        if ok: print(f"   ✅ {pp.name} ({pp.stat().st_size/1024:.0f} KB)")
        else: print(f"   ❌ {err[-500:]}")
    print("\n🎉 完成！")

def do_items(ids):
    """输出指定条目"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = set(i.strip() for i in ids if i.strip())
    found_items = []
    for name, md_path, img_dir in SOURCE_DIRS:
        if not md_path.exists(): continue
        all_items = extract_sections(md_path, img_dir)
        for it in all_items:
            if it["id"] in targets:
                it["source"] = name
                found_items.append(it)
    missing = targets - {it["id"] for it in found_items}
    if missing: print(f"⚠️  未找到: {missing}")
    if not found_items: print("❌ 没找到任何条目"); return
    md = build_markdown(found_items, title="内容精选",
                        subtitle=f"指定条目：{', '.join(sorted(targets))}")
    mp = OUTPUT_DIR / "精选内容.md"; mp.write_text(md, encoding="utf-8")
    pp = OUTPUT_DIR / "精选内容.pdf"
    ok, err = compile_pdf(mp, pp)
    if ok: print(f"✅ {pp.name} ({pp.stat().st_size/1024:.0f} KB)")
    else: print(f"❌ {err[-500:]}")
    print(f"已输出 {len(found_items)} 个条目")

def do_chapters(pattern):
    """输出章节范围，如 '1-3' 或 '1,3,5'"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    # 从模式解析目标章节号
    ch_nums = set()
    for part in pattern.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            ch_nums.update(range(int(a), int(b)+1))
        else:
            ch_nums.add(int(part))
    found_items = []
    for name, md_path, img_dir in SOURCE_DIRS:
        if not md_path.exists(): continue
        for it in extract_sections(md_path, img_dir):
            # 从章节名提取数字
            ch_m = re.search(r'第(\d+)章', it["chapter"])
            if ch_m and int(ch_m.group(1)) in ch_nums:
                it["source"] = name
                found_items.append(it)
    md = build_markdown(found_items, title=f"第{pattern}章 精选")
    mp = OUTPUT_DIR / f"第{pattern}章.md"; mp.write_text(md, encoding="utf-8")
    pp = OUTPUT_DIR / f"第{pattern}章.pdf"
    ok, err = compile_pdf(mp, pp)
    if ok: print(f"✅ {pp.name} ({pp.stat().st_size/1024:.0f} KB)")
    else: print(f"❌ {err[-500:]}")

# ══════════════════════════════════════════════
#  入口
# ══════════════════════════════════════════════

def main():
    p = argparse.ArgumentParser(description="Academic PDF Output - 学术 Markdown → PDF")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--all", action="store_true", help="输出全部内容")
    g.add_argument("--items", "-i", help="指定条目编号，逗号分隔")
    g.add_argument("--chapters", "-c", help="指定章节范围，如 '1-3' 或 '1,3,5'")
    a = p.parse_args()

    if a.all:
        do_all()
    elif a.items:
        do_items(a.items.replace("，", ",").split(","))
    elif a.chapters:
        do_chapters(a.chapters)
    else:
        # 交互模式
        print("=" * 50)
        print("  Academic PDF Output")
        print("=" * 50)
        print()
        print("你要提取什么内容？")
        print("  1. 全部内容")
        print("  2. 指定条目编号（如: 2.1.3, 3.3.2）")
        print("  3. 指定章节范围（如: 1-3 或 1,3,5）")
        print()
        choice = input("请选择 [1/2/3] (默认1): ").strip()
        if choice == "2":
            ids = input("请输入条目编号（逗号分隔）: ").strip()
            do_items(ids.replace("，", ",").split(",")) if ids else do_all()
        elif choice == "3":
            chs = input("请输入章节范围: ").strip()
            do_chapters(chs) if chs else do_all()
        else:
            do_all()

if __name__ == "__main__":
    main()
