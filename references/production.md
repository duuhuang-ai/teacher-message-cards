# 构建、渲染与交付

## 先确认输入

先完成版式选择或参考图选择，再确定正文、小标题是否需要和套数。没有用户选择、明确参考或代选授权时不要运行构建器。每次新制作按writing.md重新撰写正文，保存为本次work/input.json；历史assets/comments.json仅作参考，不是默认输入。只有明确沿用原文、只改排版或修正当前稿时复用该稿；历史资产不修改。

有参考图时，先按styles.md完成work/reference-analysis.md（结构与风格逆向、保留项和小幅调整）及work/generation-prompt.txt（新生成提示词）。保留主要画风、配色、边框及文字插画比例，先给排版预览；用户确认后锁定视觉，再按writing.md补正文并构建。明确要求直接出成品时按授权推进；预览确认后不另换视觉。参考图正文与分类不作为本批内容依据，用户图片和这些过程文件不作为公开Skill资产。

## 构建接口

使用load_workspace_dependencies返回的Python，变量PYTHON、SKILL_DIR仅表示本次解析路径。

```bash
"$PYTHON" "$SKILL_DIR/scripts/build_cards.py" --input /absolute/task/work/input.json --layout illustration --theme-config /absolute/task/work/themes.json --output-dir /absolute/task/work/build --prefix YYYY-MM-DD-评语卡-v01
```

--layout与--input必填。layout可选decorative（喜庆装饰）、text（清爽文字）、illustration（插画陪伴）；底图必须匹配正文区。--limit 8只用于用户要求的样张或内部测试，正式整套不能遗留此参数。构建器按输入条数构建，未指定数量时先新写64条。--styles筛选主题配置ID；--year仅为兼容旧调用的可选元数据，不印到卡片。目的文件已存在时拒绝覆盖。

构建器拒绝套内重复正文，默认拒绝与历史参考库完全相同的正文。可重复传--previous-input /absolute/prior/input.json，检查最近批次的原文复用；这只能检查全文相同，仍需人工审阅首句、建议、期待和实质近似。--reuse-copy仅用于用户明确授权沿用原文、当前稿排版修订或内部历史回归测试，不能用于新制作绕过检查。

外部输入用--input，数组每项至少有comment，可选card_title（仅需要印短标题时显式填写，最多12字符）。无name字段要求，无姓名空栏；历史name/title等元数据不进入印刷。标题不要含年份固定标题或分类标签，正文60—90字符、一段，不含刺耳标签。例：

```json
[
  {"card_title": "把想法说出来", "comment": "此处写完整的60—90字正文。不要用这句示意文本直接生成。"}
]
```

themes.json格式：
```json
{"themes":[{"id":"chosen-style","name":"所选风格","background":"background.png","accent":"795A94","body":"433B4C","secondary":"8B749B","heading_font":"Heiti SC","body_font":"Songti SC"}]}
```

以上themes.json与build_cards.py用于新参考自定义流程。已有样式走[可携带样式包及专用构建器](approved-styles.md)，固定逐格文字区、字体和构图；imagegen引用包内实际底图只作细节变体。背景相对配置或绝对路径；同套统一。新参考需要自定义正文区时在任务work适配，仍读取本次input.json，不写死历史路径。当前稿仅重写文案可保留已选视觉。

## 数量与样稿衔接

记录目标总数及当前阶段：排版占位预览、正式文案样稿或整套交付。预览占位字不计入正式条数。用户确认风格并指定总数后，直接补齐、构建和核验整套；64张是8页，其他数量为ceil(数量/8)页，末页只放实际卡片。不能把8张样稿复制8遍，也不能因先做过样稿而再次要求用户逐批确认。扩充已确认正式样稿时保留该稿正文并补足总数；用户明确要全新一套时全部重新撰写。

## 结构与核验

A4竖版21×29.7厘米，每张9.2×6.133厘米、横纵间距4毫米、左右安全留白各1.1厘米。可选短标题、正文、固定“爱你的老师”，无年份标题、姓名栏或签名空栏。不自动加整页横幅/分类标题/封面；参考已有大标题时可温和优化并经预览确认后使用，不能照搬负面分类。整页标题用原生文字，需在任务副本中预留页顶空间并相应调整卡片位置与核验坐标，不直接硬塞现有固定坐标。允许底图装饰框，不添加分隔线/裁切线。

原生文本框无填充无轮廓，VML内部mso-wrap-style:square（不能none）；外部环绕可none。最终无表格网格，小标题/正文/落款均可编辑。构建器输出docx与manifest，其中layout、card_title及文字区供坐标核验。空白末页位置不印底图或空文本框。

按documents技能运行render_docx.py --emit_pdf，用bundled LibreOffice，字体缺失时创建任务fontconfig指向已有系统字体，不改系统。然后从同运行时解析pdftotext：

```bash
pdftotext -bbox-layout final.pdf /absolute/task/work/render/layout.html
"$PYTHON" "$SKILL_DIR/scripts/verify_cards.py" --manifest /absolute/task/work/build/cards.manifest.json --docx /absolute/task/work/build/cards.docx --bbox /absolute/task/work/render/layout.html
```

核对原生文本框正文/可选标题/落款、A4、ceil(数量/8)页、每卡全部文字和安全区。旧manifest仍按历史结构核验，不能因此生成旧结构新成品。文本坐标不能发现插画遮字，仍须逐页看全部PNG。修改后重新渲染，不放宽核验绕过缺陷。

有WPS兼容历史时，在WPS实际查看首末页、页数与正文自动换行；滚动让最后一排完全露出。未实际打开不得声称验证通过。

## 文字对齐与留白

先确定每种文字的对齐参照：标题对应标题留白或装饰线，标签与短寄语对应实际色条，落款对应预留署名区。用底图实际边界定位文本框，再设置段落对齐；不能用整卡中心代替局部色条中心，也不能只看文本框坐标就断言居中。正文继续使用确认版式的左对齐或两端对齐等方式，不因标签偏移而把整段正文居中。

对页内8个位置分别检查。多张插画拼图裁切后的色条、标题线和留白可能略有差异，不假定每格完全相同；需要时按实际区域逐格校准。水平位置看左右余量，垂直位置看字形与色条上下留白；同时检查正文与落款距离、插画避让和整卡留白，避免落款紧贴末行或悬在过大的空白里。

先核对PDF文字边界，再查看渲染后的可见字形。字体边距、基线及句末标点可能使数学居中的文字看起来偏移，必要时按可见字形作小幅视觉校正。具体偏移量随本次底图和字体测量，不把某一套的修正毫米数或字体改成通用默认。现有verify_cards.py的安全区检查不能自动证明局部色条居中或没有插画遮挡。

只修正当前稿的位置和留白时，保留文字内容、字体、字号和插画，另存版本；比较修正前后原生文字与非目标素材，重新渲染全部页，检查8个位置及末行。按前述WPS规则完成必要的实际打开检查，不能以改过坐标代替成品验证。

## 交付

用户选择只要Word/只要PDF时按选择提供，未指定则提供两种。Word原生文字可编辑，PDF保留文字用于打印；不保证任意PDF阅读器可直接编辑。仅核验通过的docx/pdf放outputs，页面PNG、原始输入、manifest、字体缓存和日志留work。多套ZIP仅含要求的docx/pdf，不默认交付图片。
