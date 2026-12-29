# 剧情草稿 → 工作台工程

输入为工程 JSON，或 JSON 数组 / 每行一个分镜的 .jsonl（后两者加 --name 和 --dept）。可读取旧的完整工程作为输入。只读样片的布局、署名和字段结构，避免把样片的诊位名、病例和台词留在新剧本中。下面是可直接校验的 16 秒短例。

[完整示例 demo.json](demo.json) 包含两个分镜。

- 分镜至少填写 quote 和 face，建议显式写 time、level、chapter、slot、title、actor、duration。用 task、explain、reaction、result、tail 依次揭示动作、观察、反应、结果与尾句，空项省略。台词放在画面中，原声与表情同切。closing 只用于有 tail 的收尾镜。
- duration 为秒数，1–120，按 0.25 秒递增。start 相对已截取的音频，默认 0。volume 默认 100。筛选 --faces 中有秒数的主表情，确保 start + duration 不超出素材。只有图的可用在 changes。每次导出 JSON 都引用库里的素材键。
- 上表为 0–5，下表为 6–11。先 reset，再应用 changes，最后由 slot、title 和 face 写入主格。清空旁格用 {"6":["",""]}。单镜 labels 仅影响本镜，改床名后要在后续分镜持续提供完整 12 项或改工程 labels。
- time 为值班时钟，和播放时间无关。人物、时钟、班次、格子状态分别最多 16、8、11、8 字。左栏正文通常 40–60 字，依据镜再精简。来源栏与结尾大字占同一位置，需分镜。
- 涉及实际诊疗判断时先核查来源。proof 是三个字符串组成的数组，按顺序写来源和年份、判断标题、两行内的证据简述，url 为本镜对应的原文链接。无依据镜同时省略这两项。虚构读数应在剧情栏明确标作模拟。
- 典型校验：从同一目录运行 `python3 -B scripts/build.py draft.json --seconds 16`。完成后再指定 --output 和可选的 --publish。
