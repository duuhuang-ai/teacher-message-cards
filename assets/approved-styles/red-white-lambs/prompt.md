# 回纹小羊：已验收风格与小变化

## 必须保持

- 纯白底、深红直角回纹框。
- 底部四只奶白四足水彩羊，角色高度约占底部23%。
- 上方宽正文区、黑红分色居中标题、右侧老师落款。
- A4页顶原生标题及4毫米卡片间距。

## 可变化

- 小羊表情或轻微头部角度。
- 红金小配饰或鞍布纹样细节。

## 调用方式

先查看background.png与baseline-page.png，以前者为实际图像参考生成同风格小变体。只改上列细节，保留空白文字区；禁止烘焙文字、增减角色、改色系/框型/材质/布局。style.json为已验收排版依据，内含逐格位置与字体。不要从历史提示词重猜坐标。

变体若为整页背景，卡片和空白间距必须保持；不足8张时应先制作无多余空卡的单卡资产并重新核验，不直接打印空的整页底图。

## 历史生成提示词（来源记录，最终实图及style.json优先）

```text
Use case: illustration-story
Asset type: ONE SINGLE LANDSCAPE CARD BACKGROUND, not a sheet, no typography. 3:2 aspect ratio, flat front-facing print artwork.
Input image role: this is the USER-APPROVED eight-card layout. Extract the approved DESIGN LANGUAGE into ONE newly rendered clean single card background, keeping its border and lamb drawing style. Do not invent another theme or style. The input is not to be reproduced as an eight-card page.

Keep: pure WHITE card interior and pure WHITE exterior; dark oxblood red THIN straight rectangular frame with tiny Chinese geometric corner motifs (simplified square-turn line and a tiny red diamond). Frame close to all four edges, equal tiny outer white margin about 2% width. No colored/paper/cream fill, no shading behind the text area. Keep the reference's clean, understated, red-and-white Chinese New Year visual character.

At the very BOTTOM only, newly draw FOUR SMALL ivory fluffy FOUR-LEGGED LAMBS in the same delicate watercolor, fine light-brown outline style and the same small scale as the approved image: red scarf lamb looking back, lamb holding a tiny BLANK red pouch in its mouth, seated lamb with a small golden collar bell, and standing lamb turning toward its neighbor with a red bow. Keep their bodies natural quadruped sheep, not large anthropomorphic cartoon characters. Lambs evenly spaced in one continuous horizontal row across the bottom. Lambs occupy ONLY the bottom 23% of card height (y=76%-98%); may just meet the lower border. No sheep above y=75%. Feet fully visible. Keep bottom corner motifs visible. Accessories red/gold, no written signs, no text on pouches.

The TOP 74% of the entire card must be completely clear WHITE, open for later editable heading, body and signature. No placeholder lines, no ruling, no dots, no flowers or extra objects in this area. Only the thin perimeter frame/corners may be in the white area. Remove ALL Chinese titles, body placeholder strokes and signature from the input because text will be separately typeset in editable Word. There must be ZERO letters, Chinese characters, numbers, labels, watermarks or writing anywhere in output.

Single card, landscape 3:2, crisp polished detail, delicate and close to the approved reference, small redrawn lamb details but no further art-direction changes. No multiple cards, no giant blank sheet margins, no shadows or perspective.
```
