# 生产与脚本接口

从本技能目录运行脚本不要求固定cwd。以下以`SKILL_DIR`指当前技能目录，`PYTHON`指load_workspace_dependencies返回的Python；变量不替代系统环境配置。

## 本次新视觉与文案

```bash
"$PYTHON" "$SKILL_DIR/scripts/build_cards.py" --theme-config /absolute/task/work/themes.json --output-dir /absolute/task/work/build --year 2027
```

先按风格规则生成本次新底图和主题JSON；不要把直接运行脚本复用素材库当成一次新设计。未指定风格时主题JSON只放一套新设计的羊年主题，默认64条共8页；用户提供参考图或指定其他主题时放所要求的主题，多套须有明确要求。`--limit 8`每套只生成一页样张；`--styles`筛选主题JSON中的ID。不传`--theme-config`会使用素材库旧底图，仅供明确沿用或内部排版检查。`--prefix YYYY-MM-DD-老师寄语-v01`可指定文件前缀，不包含目录，遇到已有目的文件会报错，不覆盖。

外部文案用`--input /absolute/task/work/comments.json`，结构为数组。每项至少有`comment`；可选`name`。示例：

```json
[
  {"name":"", "comment":"正文为60—90字的一段寄语。实际使用时写入完整内容，此处仅说明字段。"}
]
```

成绩、特点、风格、原文标题等其他字段仅作选文元数据，不进入印刷。姓名为空时印姓名空栏；有姓名时印真实姓名。输入校验在写文件前执行，拒绝空数组、多行正文、超字数和刺耳标签；有真实姓名的输入需来源于用户。

## 自定义视觉

新风格JSON含`themes`数组，背景路径相对JSON或用绝对路径。用`--theme-config /absolute/task/work/themes.json`，此时只使用JSON内的主题，不附加羊年或其他主题。

```json
{
  "themes": [
    {
      "id": "reference",
      "name": "参考风格",
      "background": "reference-background.png",
      "accent": "795A94",
      "body": "433B4C",
      "secondary": "8B749B",
      "heading_font": "Heiti SC",
      "body_font": "Songti SC"
    }
  ]
}
```

颜色为不带井号的6位hex。字体要在当前环境可用，必要时换用已有中文字体。高级布局变化应复制脚本到任务work目录改造，不强迫参考图套默认构图。

## 渲染核验

采用2列×4行，每张9.2×6.133厘米，横纵各保留4毫米空白作为默认间距，仅按用户明确要求调整。构建后以borderless_layout.py转换为无填充、无轮廓的原生文本框，避免Word表格编辑网格线。文本框内部须设置自动换行（VML `mso-wrap-style:square`），不能用`mso-wrap-style:none`，否则WPS会让正文跨卡片溢出。形状与页面正文的外部环绕可保持none，不要混淆内部换行与外部环绕。底图使用无框版本，不保留装饰边框，不加分隔线或裁切线。整版居中，左右打印留白各1.1厘米。

构建器每套输出`.docx`和`.manifest.json`。按documents技能定位当前`render_docx.py`，用bundled运行时和LibreOffice转换，每套独立渲染目录，添加`--emit_pdf`。需要自定义字体搜索时使用任务工作区fontconfig，不改系统配置。

从依赖运行时定位pdftotext，用`-bbox-layout final.pdf layout.html`获取PDF文字坐标，然后：

```bash
"$PYTHON" "$SKILL_DIR/scripts/verify_cards.py" --manifest /absolute/task/work/build/theme.manifest.json --docx /absolute/task/work/build/theme.docx --bbox /absolute/task/work/render/layout.html
```

默认整套为64条、8页，单套交付1份Word和1份PDF。用户指定数量时核验页数为ceil(条数/8)，每页最多8张，末页只印实际条数的底图，核对统一标题、签名、姓名及每条正文的PDF提取文本。它不能识别插画遮挡，所以仍须逐页查看最终PNG。若正文落在预期文字区之外，修正排版再渲染，不放宽核验来绕过问题。

WPS兼容核验：实际打开最终Word，查看首末页的卡片正文、落款与间距，确认总页数。跳到文末后继续滚动至最后一排完整露出，再核对末页；浮动文本框的位置可能使光标停在下一页上方。检查文字按卡片内部宽度换行、不跨卡重叠、插画不遮字。未实际打开时不得声称已在WPS验证。

导出时只把核验后的Word/PDF放outputs；多套可提供ZIP，包内仅含`.docx`与`.pdf`，按风格分目录。打包后核对每套各1份Word和1份PDF；默认单套共2个文件；仅用户要求四套时共8个文件。页面PNG、风格对比图、原始输入、manifest、字体缓存、坐标文件和核验日志留work，不放进成品包或默认展示。用户另行明确要求图片时才提供图片，不额外印成封面。
