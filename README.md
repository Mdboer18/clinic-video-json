# clinic-video-json｜医院值班短剧分镜

给 Agent 一个科室、一段班次和目标时长，拿到一份能在**值班片场**里继续剪辑的分镜 JSON。你可以从一句选题开始，也可以交给它一份旧剧本，调整节奏、人物和结局。

> **试试这句**
>
> 请用 `$clinic-video-json` 写一集 5 分钟的心内科夜班。开场让一位戴着怀表的病人反复问时间，结尾揭晓原因。用虚构人物，医学判断附原文链接。沿用现有表情和配套原声，交付总长恰好 300 秒的可编辑 JSON。

Agent 负责写对白、安排病例和核对资料。随附的 Python 脚本负责补齐工程字段，检查每镜时长、表情与原声配对，并列出人物在 12 个诊位里的状态变化。

**生成分镜 JSON 需要 Python 3.10+，独立模式只用标准库。** 工程通过编号引用素材。要预览画面、试听原声或导出 MP4，还需要本地工作台和配套素材库。仓库不含图片、音乐或成片。

## 安装到 Agent

### 让 Codex 安装

把下面这段话发给 Codex 即可。技能入口 [SKILL.md](SKILL.md) 就在仓库根目录。

```text
请用 $skill-installer 安装 GitHub 仓库 Mdboer18/clinic-video-json 的根目录技能。
参数为 --path . --name clinic-video-json。
安装后运行 references/demo.json 的 16 秒示例，确认能生成两个分镜。
```

### 手动安装

下面的命令适用于 macOS 和 Linux，按所用工具选择一条。已安装同名技能时，请先确认旧目录里有没有自己的修改。

**Codex**

```sh
git clone https://github.com/Mdboer18/clinic-video-json.git "${CODEX_HOME:-$HOME/.codex}/skills/clinic-video-json"
```

**Claude Code**

```sh
git clone https://github.com/Mdboer18/clinic-video-json.git "$HOME/.claude/skills/clinic-video-json"
```

**其他支持 Agent Skills 的工具**可以[下载 ZIP](https://github.com/Mdboer18/clinic-video-json/archive/refs/heads/main.zip)，解压后将含有 `SKILL.md` 的文件夹改名为 `clinic-video-json`，连同子目录放进对应的技能目录。

安装后新开一个会话。Codex 里用 `$clinic-video-json` 调用；其他工具按各自的技能调用方式使用。

## 跑通第一个例子

[《报时服务》](references/demo.json) 的第一镜里，老吕手里攥着怀表，却问医生几点了。第二镜切到护士站，老吕又打来电话。运行下面的命令，能看到主角切换时，01 床的状态从“问时间”变成“对表”。

先进入含有 `SKILL.md` 的仓库根目录。按上文安装的 Codex 用户可以运行 `cd "${CODEX_HOME:-$HOME/.codex}/skills/clinic-video-json"`。Windows 下可用 `py -3` 代替 `python3`。

```sh
python3 -B scripts/build.py --standalone references/demo.json --seconds 16 --trace --output demo-project.json
```

运行成功后，当前目录会多一个 `demo-project.json`。终端会显示每镜的诊位状态和这行摘要：

```text
报时服务 · 2 镜 · 16 秒 · 2 组原声 · 0 个出处链接
```

再跑一次时请换个输出文件名。脚本会拒绝覆盖已有文件。

## 写一集自己的故事

### 1. 给 Agent 讲清楚你要什么

| 想做的事 | 可以直接发给 Agent 的话 |
| --- | --- |
| 写新一期 | 用 `$clinic-video-json` 写 3 分钟口腔科晚班。开头有人拿着一颗没掉的牙来挂号，最后解释清楚。 |
| 改已有工程 | 用 `$clinic-video-json` 把这份 JSON 压到 180 秒。保留首尾和复诊线，核对前后诊位，另存一份。 |
| 检查连续性 | 用 `$clinic-video-json` 检查这集有没有病人转科后还占着原床位、检查结果提前出现或原声不够长的情况。先列出镜号和原因。 |

建议先把人物放进诊位，再编排每次出场。例如一位患者从急诊转入监护室时，要同时清空原位、更新新位置。用 `--trace` 可以逐镜查看状态，方便发现角色同时出现在两处的问题。

### 2. 准备草稿

想手写时，可以从这份最小草稿开始，保存为 UTF-8 的 `draft.json`：

```json
{
  "name": "夜班第一问",
  "dept": "心内科",
  "scenes": [
    {
      "time": "21:10",
      "slot": 0,
      "actor": "01 床 · 老吕",
      "title": "问时间",
      "quote": "“大夫，几点了？”",
      "task": "你指了指墙上的钟。",
      "explain": "他低头看了一眼自己的怀表。",
      "face": "f115",
      "duration": 8
    }
  ]
}
```

这里只写了一镜。要做完整一集，在 `scenes` 中继续添加分镜。也可以输入分镜数组或每行一个分镜的 `.jsonl` 文件，这两种写法要在命令中补上 `--name` 和 `--dept`。

| 字段 | 怎么填 |
| --- | --- |
| `quote`、`face` | 每镜必填。主台词和带配套原声的表情编号。 |
| `time`、`duration` | 前者是画面里的值班时间，后者是分镜播放秒数。单镜 1–120 秒，按 0.25 秒递增。 |
| `start` | 在配套原声片段中从第几秒开始播放，默认从头开始。 |
| `slot`、`changes` | 主角所在格和旁格变化。上表编号 0–5，下表 6–11。未更新的格子沿用上一镜状态。 |
| `reaction`、`result`、`tail` | 依次揭示现场反应、关键结果和收尾台词。 |
| `proof`、`url` | 出处栏依次写来源及年份、判断标题、证据简述，并附原文链接。 |

完整写法见[分镜字段说明](references/draft.md)。医学剧情使用虚构角色，模拟读数需明确标注。脚本只检查出处字段的格式和完整性，医学结论还要由编剧对照指南或论文原文核实。

### 3. 校验并保存

```sh
# 查素材编号和原声可用秒数
python3 -B scripts/build.py --standalone --faces

# 仅校验，打印诊位变化
python3 -B scripts/build.py --standalone draft.json --trace --seconds 8

# 校验通过后写入新文件
python3 -B scripts/build.py --standalone draft.json --seconds 8 --output night.json
```

`--seconds` 用来核对**精确总时长**。上例是一镜 8 秒，五分钟的工程填写 `--seconds 300`。如果只要求大约五分钟，可以省略该参数，查看脚本汇报的实际时长。脚本不会为了凑时长自动拉长镜头。

## 在本机工作台继续剪辑

已经有值班片场的用户可以点击左上角片名，在「工程管理」中选择「导入 JSON」。也可以把 `CLINIC_HOME` 设为可信工作台根目录的绝对路径，目录中应有 `Library` 和 `clinic-studio`。下面以 macOS 或 Linux 为例，先把路径换成自己的工作台位置。

```sh
export CLINIC_HOME="/path/to/ClinicStudio"
python3 -B scripts/build.py --faces
python3 -B scripts/build.py references/demo.json --seconds 16 --publish
```

确认终端显示“工作台模式”后，最后一条命令会检查本机 WAV 文件和逐镜排版，并在本机 `Projects` 中新建工程。刷新工作台，按片名找到《报时服务》。**这里的 `--publish` 只写入本机工程列表。**

| 检查项 | 独立模式 | 工作台模式 |
| --- | --- | --- |
| 分镜字段、时长、诊位状态、出处格式 | 支持 | 支持 |
| 表情与原声余量 | 内置编号和标称时长 | 本地素材库和实际 WAV 时长 |
| 逐镜排版检查、自定义素材 | 需在工作台复核 | 支持 |
| 交付文件 | `--output` 输出 JSON | `--output` 输出 JSON，`--publish` 另存到工作台 |

脚本可自动发现同级安装的工作台。需要在不同机器间传递带有自定义素材的工程时，请一并准备对应素材库，并确认有权分享这些文件。

## 常见问题

| 遇到的情况 | 处理方法 |
| --- | --- |
| 提示原声不足 | 用 `--faces` 查看片段长度，确保 `start + duration` 不超过它。可提前入点、缩短本镜或拆镜。 |
| 主表情提示缺少配套原声 | 标为“仅旁格”的图片只能放在 `changes`。主镜请选择带秒数的编号。 |
| 诊位里还留着上一位患者 | 在 `changes` 中用 `{"6":["",""]}` 清空第 6 格。整张表重新开始时用 `reset: true`。 |
| 收尾大字和出处栏冲突 | 把出处放在判断发生的那一镜，另起一镜用 `closing: true` 展示尾句。 |
| 只想检查旧稿 | 传入原 JSON 并加 `--trace`，省略 `--output` 和 `--publish`。 |

## 开发与测试

- [SKILL.md](SKILL.md) 规定 Agent 如何写作、查证和交付工程。
- [scripts/build.py](scripts/build.py) 读取草稿、补全字段并执行校验。
- [scripts/portable.py](scripts/portable.py) 提供独立模式的素材编号、工程结构和诊位规则。

在仓库根目录运行回归测试，覆盖工程往返读写、时长不匹配、无效素材和文件覆盖保护等场景。

```sh
python3 -B -m unittest discover -s tests
```
