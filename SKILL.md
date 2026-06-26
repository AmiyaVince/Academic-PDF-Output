# Academic PDF Output Skill

将已有的学术 Markdown（教材/论文/课件）按需提取并导出为排版精美的 PDF，支持中文、LaTeX 公式、图片。

> **前置步骤**：Markdown + images/ 由 MinerU skill 负责解析 PDF 生成，不属于本 skill 范围。

## 适用场景

- 教材 Markdown → 完整习题集 PDF / 精选题目 PDF
- 论文 Markdown → 期刊格式 PDF
- 课件 Markdown → 讲义 PDF
- 任意结构化 Markdown → 按条目编号或章节范围筛选输出

---

## 依赖检查 & 安装（仅首次需要，已有则自动跳过）

以下步骤在 macOS 上完成，每个组件先检查是否已安装，**已有则跳过，不会重复安装**。

### 一键检查

```bash
~/bin/pandoc --version >/dev/null 2>&1    && echo "✅ pandoc"    || echo "❌ pandoc 缺失"
ls /Library/TeX/texbin/xelatex >/dev/null 2>&1 && echo "✅ BasicTeX" || echo "❌ BasicTeX 缺失"
kpsewhich ctexart.cls >/dev/null 2>&1     && echo "✅ ctex"      || echo "❌ ctex 缺失"
```

### 1. pandoc（Markdown → LaTeX 转换器）

```bash
# 如果上面显示 ❌ pandoc 缺失，则运行：
curl -L "https://github.com/jgm/pandoc/releases/download/3.6.4/pandoc-3.6.4-arm64-macOS.zip" -o /tmp/pandoc.zip
unzip /tmp/pandoc.zip -d /tmp/
mkdir -p ~/bin
cp /tmp/pandoc-3.6.4-arm64/bin/pandoc ~/bin/pandoc
chmod +x ~/bin/pandoc
```

### 2. BasicTeX（LaTeX 排版引擎）

```bash
# 如果上面显示 ❌ BasicTeX 缺失，则运行：
curl -L "https://mirror.ctan.org/systems/mac/mactex/mactex-basictex-20260301.pkg" -o /tmp/basictex.pkg
open /tmp/basictex.pkg   # 弹出 GUI 安装器，输入密码
```

### 3. ctex（中文 LaTeX 支持）

```bash
# 如果上面显示 ❌ ctex 缺失，则运行：
sudo /Library/TeX/texbin/tlmgr update --self
sudo /Library/TeX/texbin/tlmgr install ctex
```

---

## 流程

```
                 ┌── 一次性准备（上面三步）──┐
                 │ ✅ pandoc              │
                 │ ✅ BasicTeX            │
                 │ ✅ ctex                │
                 └───────────┬───────────┘
                             │
  Markdown + images/  ←──────── MinerU skill（不属于本 Skill）
         │
         ▼
  academic_pdf.py  ←────────── 本 Skill
         │
         ├── --all              全部内容
         ├── --items "2.1,3.3"  指定条目
         ├── --chapters "1-3"   章节范围
         │       或交互模式
         ▼
  pandoc → xelatex + ctex 模板
         │
         ▼
      📄 PDF
```

## 文件结构

```
Academic PDF output Skill/
├── SKILL.md              ← 本文件
├── academic_pdf.py       ← 核心脚本
└── ctex-template.tex     ← LaTeX 排版模板（中文/图片居中/跨页保护）
```

## 使用方法

```bash
cd /path/to/解析结果/

# 交互模式（推荐首次使用）
python3 "../Academic PDF output Skill/academic_pdf.py"

# 全部内容
python3 "../Academic PDF output Skill/academic_pdf.py" --all

# 指定条目编号
python3 "../Academic PDF output Skill/academic_pdf.py" --items "2.1.3,2.2.1,3.3.2"

# 指定章节范围
python3 "../Academic PDF output Skill/academic_pdf.py" --chapters "1-3"
```

交互模式会询问：

```
你要提取什么内容？
  1. 全部内容
  2. 指定条目编号（如: 2.1.3, 3.3.2）
  3. 指定章节范围（如: 1-3 或 1,3,5）
请选择 [1/2/3] (默认1):
```

---

## 换教材配置

编辑 `academic_pdf.py` 顶部：

```python
# 源文件：{名称: (md路径, images目录)}
SOURCE_DIRS = [
    ("上册", BASE / "教材A/教材A.md", BASE / "教材A/images"),
    ("下册", BASE / "教材B/教材B.md", BASE / "教材B/images"),
]

# 排版
IMG_WIDTH = "40%"        # 图片宽度（论文可用 "80%"）
ITEM_SPACING = "5cm"     # 条目间距（习题作答区用 5cm，论文用 0pt）
TITLE = "学术资料"        # PDF 封面标题
```

---

## 目录结构约定

```
电路/
├── 解析结果/                     ← MinerU 解析输出
│   ├── 教材A/
│   │   ├── 教材A.md              ← 完整 Markdown
│   │   └── images/               ← 图片（文件名为 前缀_hash.jpg）
│   ├── 教材B/
│   │   ├── 教材B.md
│   │   └── images/
│   └── 习题集/                   ← PDF 输出目录
│       ├── 上册-电工技术.pdf
│       └── ...
└── Academic PDF output Skill/   ← 本 Skill 目录
```

---

## 排版特性

| 特性 | 实现 |
|------|------|
| 中文字体 | macOS 系统宋体/黑体（ctex fontset=mac） |
| 数学公式 | LaTeX 原生渲染（$...$ 行内, $$...$$ 行间） |
| 图片 | 自动居中、等比缩放、宽度可配 |
| 跨页保护 | `\nopagebreak[4]` 每条目不跨页断裂 |
| 页面 | A4，margin 2.5cm，自动页码 |
