# 期末评语生成 Skill

为 Codex 制作的中文期末评语卡 Skill。先选择版式或提供参考图，每次新制作重新撰写整套内容，最后生成可编辑 Word 和可打印 PDF。独立卡片裁剪即可发放，无需填写学生姓名。

## 使用流程

1. 选择喜庆装饰款、清爽文字款、插画陪伴款，或上传喜欢的参考图。已经明确版式时直接采用。
2. 根据本次用途、对象和语气重新写评语。未指定数量时默认新写64条；每条60—90字，一段写完。历史文案仅作写法参考，不能只换标题、替换少量词语或重排顺序后再次交付。
3. 制作 A4 竖版卡片，每页2列×4行、8张，横纵间隔4毫米，交付 Word 和 PDF。64张为8页，也可以指定其他数量或先做8张样稿。

每张为「可选短标题 → 寄语正文 → 爱你的老师」，不设置姓名栏、固定年份标题或签名空栏。标题、正文和落款均为 Word 原生可编辑文字，插画与文字分开。PDF保留文字用于打印，不保证所有PDF阅读器都能直接改字。

有参考图时按参考安排边框、留白、文字和插画；允许装饰边框，不添加裁切线、分隔线、分类横幅或封面。参考图中的具体学生表现不作为写作事实。

每次新制作也会重新创作视觉，保持同套统一。只有明确要求沿用原样、只改文字或修正当前稿时才保留当前视觉；只有明确沿用原文、只改排版或修正当前稿时才复用正文。过去确认某一批文案不代表以后固定复用。

## 安装到 Codex

将本仓库下载或克隆到 Codex 的 skills 目录，文件夹名称保持 `teacher-message-cards`：

```bash
git clone https://github.com/duuhuang-ai/teacher-message-cards.git ~/.codex/skills/teacher-message-cards
```

如果目录已存在，先保留原目录和自己的修改，避免覆盖。安装后重新打开 Codex。

## 调用示例

先选择版式：

```text
用 $teacher-message-cards 制作一套期末评语卡，先让我选版式。
```

上传参考图后：

```text
用期末评语 Skill，按这张图的风格制作，重新写32条温暖鼓励的评语。
```

直接指定视觉：

```text
用期末评语 Skill，制作羊年喜庆装饰款，写64条不同的评语，语气自然，建议具体。
```

修改当前稿：

```text
保留这套正文，只调整落款和留白。
```

```text
保留这个版式，全部重新写一套正文。
```

## 运行条件

完整流程需要 Codex 中可用的图像生成能力、`imagegen`、`documents`技能与文档渲染依赖。仓库包含本Skill及排版代码，不包含这些外部能力。缺少相关能力时不能保证直接完成新插画和PDF。

脚本使用 Python 3、`python-docx`和`lxml`。独立环境可运行：

```bash
python -m pip install -r requirements.txt
```

默认字体为`Songti SC`、`Heiti SC`。其他系统需在主题JSON中指定已安装的中文字体并检查渲染。Word转PDF使用文档技能提供的LibreOffice和Poppler；WPS兼容性需实际打开检查。

## 脚本入口

先选版式或参考图，在任务目录准备本次新写的`input.json`、无字底图和`themes.json`，格式见[生产参数](references/production.md)。底图留白必须适合选定布局；需要自定义文字位置时在任务目录适配脚本。

```bash
python scripts/build_cards.py \
  --input /absolute/task/work/input.json \
  --layout illustration \
  --theme-config /absolute/task/work/themes.json \
  --output-dir /absolute/task/work/build \
  --prefix YYYY-MM-DD-期末评语卡-v01
```

`--input`与`--layout`必填。layout可选`decorative`、`text`、`illustration`。加`--limit 8`仅制作8张。构建器输出Word及内部核验清单，PDF需经过渲染步骤生成。

构建器拒绝套内重复正文，默认拒绝与历史参考库完全相同的正文。可重复传入`--previous-input /absolute/prior/input.json`检查最近批次；仍需审阅近似表达和整段主线。仅在明确授权沿用原文、当前稿排版修订或内部历史回归测试时使用`--reuse-copy`。

仓库中的历史底图仅用于明确沿用或内部检查。历史64条仅作写法参考；新制作必须先准备新正文，不会自动填入固定文案。

## 内容与检查

- [SKILL.md](SKILL.md)：制作流程和交付要求。
- [写作规则](references/writing.md)：每次新写、事实约束、特点、建议和语气。
- [版式规则](references/styles.md)：版式选择、参考图处理和同主题视觉变化。
- [生产参数](references/production.md)：输入、主题配置、排版、渲染和验收。
- `assets/comments.json`：历史64条通用写法参考，不是具体学生档案，不作为默认输入。
- `scripts/`：Word构建、原生文本框排版和PDF文字坐标核验。

交付前核对本次输入与成品正文一致，检查数量、字数、重复、分页、插画遮挡和文字越界，并逐页查看渲染结果。遇到WPS兼容历史时，实际查看首末页和完整底行卡片；未打开不得声称已验证。过程图片和清单保留在任务目录，默认仅交付Word和PDF。

示例插画由AI生成。仓库不包含真实学生名单、飞书数据、个人成品或本地缓存。
