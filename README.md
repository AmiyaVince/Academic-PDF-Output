# Academic PDF Output

> 从结构化 Markdown 到排版精美的学术 PDF，一行命令。

## 亮点

- 🎯 **交互式提取** — 不是你去找内容，是内容来找你。输入"2.1.3, 3.3.2"直接拿到对应 PDF
- 🇨🇳 **中文原生** — 基于 ctex + macOS 系统字体，不是 hack，是标准的学术排版
- 📐 **数学公式** — LaTeX 原生渲染，行内 $E=mc^2$ 和行间积分矩阵一律准确
- 🖼️ **图片自适应** — MinerU 导出的图片自动居中、等比缩放、不超出页面
- ⚡ **零运行时依赖安装** — pandoc 是单文件二进制，BasicTeX 是系统级，装一次用一辈子
- 🔧 **三行配置换教材** — `SOURCE_DIRS` 改路径，`IMG_WIDTH` 调大小，`ITEM_SPACING` 控留白

## 安装

```bash
# 1. pandoc（GitHub 预编译，不需要 brew）
curl -L "https://github.com/jgm/pandoc/releases/download/3.6.4/pandoc-3.6.4-arm64-macOS.zip" -o /tmp/pandoc.zip
unzip /tmp/pandoc.zip -d /tmp/ && mkdir -p ~/bin
cp /tmp/pandoc-3.6.4-arm64/bin/pandoc ~/bin/pandoc

# 2. BasicTeX（macOS .pkg，双击安装）
curl -L "https://mirror.ctan.org/systems/mac/mactex/mactex-basictex-20260301.pkg" -o /tmp/basictex.pkg
open /tmp/basictex.pkg

# 3. ctex 中文包
sudo /Library/TeX/texbin/tlmgr update --self
sudo /Library/TeX/texbin/tlmgr install ctex
```

## 用法

```bash
cd 解析结果/

# 交互模式
python3 "../Academic PDF output Skill/academic_pdf.py"

# 全部
python3 "../Academic PDF output Skill/academic_pdf.py" --all

# 精选
python3 "../Academic PDF output Skill/academic_pdf.py" --items "2.1.3,2.2.1,3.3.2"

# 章节
python3 "../Academic PDF output Skill/academic_pdf.py" --chapters "1-3"
```

交互模式会直接问你：

```
你要提取什么内容？
  1. 全部内容
  2. 指定条目编号（如: 2.1.3, 3.3.2）
  3. 指定章节范围（如: 1-3 或 1,3,5）
```

## 目录结构

你的项目应该是这样：

```
教材项目/
├── 解析结果/                     ← MinerU 解析输出
│   ├── 教材A/教材A.md + images/
│   └── 教材B/教材B.md + images/
└── Academic PDF output Skill/   ← 本仓库
    ├── academic_pdf.py
    └── ctex-template.tex
```

## 配置

```python
# 编辑 academic_pdf.py 顶部
SOURCE_DIRS = [("书名", Path("教材.md"), Path("images/"))]  # 源文件
IMG_WIDTH = "40%"       # 图片宽度
ITEM_SPACING = "5cm"    # 条目间距（习题作答区）
TITLE = "标题"           # PDF 封面标题
```

## 技术栈

`Markdown → pandoc → xelatex + ctex → PDF`

- **pandoc** 3.6.4 — 单文件二进制，免 brew
- **XeLaTeX** — 原生 Unicode + 系统字体
- **ctex** — 中文 LaTeX 标准方案
- **Python** 3 — 纯标准库，不依赖 pip

## License

MIT
