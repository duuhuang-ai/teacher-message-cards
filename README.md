# 期末评语生成 Skill

为 Codex 制作的中文老师寄语卡 Skill。输入一句需求，生成可编辑 Word 和可打印 PDF。

## 默认效果

- 使用已确认的 64 条通用寄语，每条 60—90 字、一段写完；也可根据老师提供的真实信息重新撰写。
- A4 竖版，2 列 × 4 行，每页 8 张，共 8 页。
- 无边框、无分隔线、无裁切线，卡片横纵间距均为 4 毫米。
- 固定结构为「2027·老师寄语 → 姓名栏 → 寄语正文 → 爱你的老师及签名栏」。年份可指定。
- 无参考图时默认只做一套羊年主题，每次重新设计配色、小羊动作和装饰构图；同一套保持统一。
- 有参考图或指定其他主题时优先按要求制作。只有明确要求沿用原样时才复用底图。
- 标题、姓名、正文和落款均为 Word 原生可编辑文字；插画为图片。只交付 Word 和 PDF。

## 安装到 Codex

将本仓库下载或克隆到本地 Codex 的 skills 目录，文件夹名称保持 `teacher-message-cards`。例如：

```bash
git clone https://github.com/duuhuang-ai/teacher-message-cards.git ~/.codex/skills/teacher-message-cards
```

如果该目录已经存在，请先保留原目录，再安装到合适的位置，避免覆盖自己的修改。安装后重新打开 Codex，并用下面的示例调用。

## 调用示例

```text
用 $teacher-message-cards 帮我生成一套期末评语。
```

```text
用期末评语生成 Skill，做一套更喜庆的羊年风格，红金配色。
```

```text
参考我上传的图片风格，生成一套老师寄语卡。
```

```text
先做一页八张样张，只交付 Word 和 PDF。
```

```text
沿用上一版样式，只修改我给出的文字。
```

## 运行条件

完整流程需要 Codex 中可用的图像生成能力，以及 `imagegen`、`documents` 技能和文档渲染依赖。这个仓库包含寄语 Skill 与排版代码，不包含这些外部能力；缺少它们时不能保证直接完成新插画和 PDF。

脚本使用 Python 3、`python-docx` 和 `lxml`。在独立 Python 环境中使用脚本时，可运行：

```bash
python -m pip install -r requirements.txt
```

默认使用 `Songti SC`、`Heiti SC` 字体。其他系统需在主题 JSON 中指定已安装的中文字体，并检查最终渲染。Word 转 PDF 使用文档技能提供的 LibreOffice 和 Poppler；WPS 兼容性需实际打开文档检查。

## 脚本入口

每次新设计先生成一张无字、无框的 3:2 横向卡片底图，再在任务目录准备主题 JSON。格式见 [生产参数](references/production.md)。

```bash
python scripts/build_cards.py \
  --theme-config /absolute/task/work/themes.json \
  --output-dir /absolute/task/work/build \
  --year 2027
```

加上 `--limit 8` 仅制作一页。使用 `--input /absolute/task/work/comments.json` 传入新文案。构建脚本输出 Word 和内部核验清单，PDF 需经过文档渲染步骤生成。

仓库自带的四张无框底图仅作主题和留白示例，用于明确沿用或内部检查。直接运行构建脚本会使用已有底图；完整 Skill 工作流会重新生成插画。

## 内容与检查

- [SKILL.md](SKILL.md)：默认行为、制作流程和交付要求。
- [写作规则](references/writing.md)：事实约束、成绩表现、特点与语气。
- [风格规则](references/styles.md)：参考图处理和同主题变化要求。
- [生产参数](references/production.md)：主题配置、排版、渲染和验收。
- `assets/comments.json`：64 条通用模板，不是具体学生档案，使用前需确认是否符合实际表现。
- `scripts/`：Word 构建、无框文本框排版与 PDF 文字坐标核验。

最终交付前检查页数、字数、64 条正文一致性、插画遮挡和文字越界，并逐页查看渲染结果。文本框开启内部自动换行，避免 WPS 中出现跨卡文字重叠。

示例插画由 AI 生成。仓库不包含真实学生名单、飞书数据、个人成品或本地缓存。
