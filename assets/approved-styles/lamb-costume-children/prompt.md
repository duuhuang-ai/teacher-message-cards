# 羊装萌童：已验收风格与小变化

## 必须保持

- 暖米白水彩、细金双层圆角框、淡彩标题。
- 右侧穿小羊连体衣的人类萌童，不能改为四足羊。
- 左文右图，梅枝、灯笼、云纹只在边角。
- 八格不同角色与各格文字区保持，页间4毫米空白。

## 可变化

- 现有角色的表情、轻微手势。
- 围巾、衣服纹样和小道具细节。

## 调用方式

先查看background.png与baseline-page.png，以前者为实际图像参考生成同风格小变体。只改上列细节，保留空白文字区；禁止烘焙文字、增减角色、改色系/框型/材质/布局。style.json为已验收排版依据，内含逐格位置与字体。不要从历史提示词重猜坐标。

变体若为整页背景，卡片和空白间距必须保持；不足8张时应先制作无多余空卡的单卡资产并重新核验，不直接打印空的整页底图。

## 历史生成提示词（来源记录，最终实图及style.json优先）

```text
Use case: illustration-story. Create ONE print-ready contact sheet of eight blank comment-card backgrounds, not a poster with text. The attached newest reference image is a visual-style and layout reference, not an edit target or a source of wording.

Preserve the reference's gentle Chinese New Year watercolor picture-book style: warm ivory background, thin warm-brown hand-drawn outlines, delicate double gold rounded-corner ornamental frames, airy golden cloud curls at bottom corners, coral-pink plum blossoms on a brown branch at top-left, small red lanterns or a Chinese knot at top-right, sparse golden stars and little fireworks. No huge page banner. The children are HUMAN TODDLERS WEARING LAMB ONESIES, not actual animal sheep: oversized round heads, large glossy dark-brown eyes, tiny chestnut bangs, rosy warm faces, fluffy cream curly lamb hoods with honey-gold curled horns, soft pastel outfits, little red scarves. Keep this exact overall medium and palette, with light watercolor texture and crisp warm outlines. No 3D, no felt, no heavy texture.

Page layout: clean pure-white portrait page, exactly TWO COLUMNS by FOUR ROWS, eight complete independent landscape cards of equal dimensions and approximately3:2 aspect. Generous clean white margins and identical WHITE gutters, no cutting lines. Each card has a VERY LIGHT CREAM interior and delicate rounded gold ornamental edge. All 8 card frames are equal size and aligned. Do NOT reproduce photographic gray background or dotted grid from the reference.

Blank text zones are crucial: inside EVERY card leave its LEFT HALF and top-left-central area spacious and clean, completely EMPTY. The blank title region is x7%-55%, y19%-32%; the blank paragraph region is x6%-57%, y36%-75%; blank teacher-signature region x16%-54%, y83%-91%. The plum blossom branch stays near the top edge (top15%) and far upper-left, never crosses the title area. Fireworks and stars stay at top edge or immediately next to character, never scatter inside the empty paragraph area. Keep ALL character bodies, hands, props, desks, backpacks and scene elements to x61%-95% of each card; shrink secondary props slightly for clear separation. Character heads at approximately y29%-50%, feet and scenes end at y91%. Bottom-left gift boxes must be TINY, within x3%-12%, y85%-96%, clear of signature area. Clouds are sparse along the bottom edge, not behind the paragraph or signature.

Eight cards row-major, each one newly drawn with SMALL variations from reference:
1 mustard-yellow lamb-suit child smiling gently, pencil in hand and an open book on a small honey-brown desk, slight tilted head, scarf with tiny dots;
2 blush-cream lamb-suit child seated on a peach cushion, hugging a coral heart pillow, shy sweet smile;
3 light-leaf-green lamb-suit child holding a gold star with both hands, slightly raised arms, red scarf;
4 sky-blue lamb-suit child placing a small blue notebook into a yellow backpack, two tiny books at feet;
5 lavender lamb-suit child standing on a low warm-gray rock holding a tiny coral pennant, quietly proud smile;
6 buttery-yellow lamb-suit child crouching with a magnifying glass, observing a little sprout and a tiny mushroom at lower-right;
7 soft-coral lamb-suit child writing in an open book at a small desk, focused expression and a slightly different pencil grip;
8 mint lamb-suit child stepping up pastel rainbow blocks, one small hand raised in greeting, star patch and red scarf.

Retain a similar composition and visual density to reference, but redraw expressions, head angles, scarf patterns, accessory details, flower spacing and cloud curls. Do not directly trace or crop any reference illustration. Unified characters and consistent rendering across all8. DO NOT PUT ANY TEXT OR PLACEHOLDER MARKS ANYWHERE: no Chinese characters, no decorative Fu characters on lanterns, no numbers, letters, names, headings, signatures, blank-name lines, logos, watermarks, gray text bars or seals. Typography is added separately after generation.
```
