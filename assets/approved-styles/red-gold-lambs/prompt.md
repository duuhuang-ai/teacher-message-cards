# 红金萌羊：已验收风格与小变化

## 必须保持

- 暖米白、朱红与金黄，圆润深棕勾线，非水彩/毛毡。
- 红金圆角框、红旗签、八个右侧小羊动作，左侧正文。
- 粉金暖心寄语区、顶部横幅与各格校准后的文字位置。
- 以最后居中修正版为准，不从旧构建脚本猜坐标。

## 可变化

- 八格现有角色的表情、围巾纹样。
- 不扩大占位的手持小道具细节。

## 调用方式

先查看background.png与baseline-page.png，以前者为实际图像参考生成同风格小变体。只改上列细节，保留空白文字区；禁止烘焙文字、增减角色、改色系/框型/材质/布局。style.json为已验收排版依据，内含逐格位置与字体。不要从历史提示词重猜坐标。

变体若为整页背景，卡片和空白间距必须保持；不足8张时应先制作无多余空卡的单卡资产并重新核验，不直接打印空的整页底图。

## 历史生成提示词（来源记录，最终实图及style.json优先）

```text
Use case: illustration-story
Asset: A4 portrait print-ready whole-page blank decorative background for 8 Chinese teacher comment cards. Attached image is STYLE AND LAYOUT REFERENCE only; no copying any exact text or tracing original characters.
Maintain the reference's main illustration style: warm cream paper, festive vermilion red and golden yellow accents; soft rounded dark-brown cartoon outlines, ivory chibi lambs with oversized fluffy heads, tiny horns, peach cheeks, flat illustrated coloring with gentle shading. Preserve red rounded outer card frames with inset fine golden dashed borders, top-left red ribbon tag, centered title zone with subtle gold swoosh underneath, left text area/right lamb, pink rounded bottom blessing capsule and small pale-gold capsule label. No watercolor, no felt, no 3D.
ONE full A4 page, exact 2 columns × 4 rows of EIGHT independent horizontal cards, not six. Output portrait A4-like ratio 210:297, high resolution. Precise composition in millimeters: page210×297, card92×61.333; card lefts11,107; row tops25,90.333,155.666,221; horizontal and vertical gaps4; last bottom282.333. Warm cream page outside cards. Thin rounded deep-red border exactly on each card rectangle, inset gold dashed line2mm inside.
At page top y3..21mm, a shallow red-and-gold festive ribbon banner with scalloped top, golden trim, small bow at lower center, one small standing lamb with lantern at each end; broad blank central ribbon region x45..165mm,y7..17mm for later editable heading. NO writing in banner. Small lamb details and scarf/lantern ornaments redesigned slightly, retain reference atmosphere.
Each card must be a clean reusable NO-TEXT background. Top-left blank red folded flag tag at local x4..25,y3..13mm, golden tiny star on flag edge; NO numerals or letters. Keep local x32..80,y4..12mm clear for red four-character title, with small pale gold sweep under title near y13mm.
Left body zone x5.5..57mm,y16..46mm MUST be completely blank cream and unobstructed. Large chibi lamb sits or stands ONLY on right x60..87mm,y19..52mm, with small grass/book base, nothing left of x59mm. Variants in reading order: 1 lamb red scarf holding golden five-point star close to chest; 2 lamb small academic cap reading blue book on two stacked books; 3 lamb red beret holding palette and paintbrush; 4 cheerful lamb with small red cape holding gold rosette (NO giant trophy); 5 lamb reading green book seated beside two books and tiny lightbulb; 6 walking lamb with light-blue backpack and small gold bell; 7 lamb watering small yellow flower in pot; 8 lamb smiling and holding rolled blank scroll with red ribbon. New facial details, pose and accessory details but same character style and proportions.
At local x6..59,y51..57mm place low flat pale-blush-pink rounded capsule for future short blessing, and above it local x6..26,y48..51mm a tiny pale-gold capsule label. No text in either. Signature zone x62..87,y55..59mm must remain plain cream with no overlap. Decorations only very small gold stars near top-right corners, sparse enough for clean text.
No text, no Chinese glyphs, no numbers (including2027), no letters, no logos, no watermarks, no name lines, no cutting guides, no shadows between cards. Avoid large flowers around body, extra lambs inside a card or changing the palette. Do not render placeholder bars: all text will be added separately by typesetting program.
```
