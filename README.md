# clinic-video-json · 医院值班分镜

让支持 Agent Skills 的编程助手按一句选题写原创短剧，生成值班片场可编辑的分镜 JSON。适合医院值班、候诊室群像和多病例交叉叙事。脚本可以补全工程、核算总时长、检查原声余量、追踪两排共 12 个诊位的状态。

> **试一句**　请用 `$clinic-video-json` 写一集 5 分钟的心内科夜班。让两个候诊角色在结尾重逢，核对涉及的医学资料，交付 300 秒的可编辑 JSON。

## 安装

把本仓库链接交给能安装技能的 Agent，告诉它：

> 安装 https://github.com/Mdboer18/clinic-video-json 根目录的技能，目录名保留 clinic-video-json。运行 16 秒示例验证安装。

也可以把仓库克隆到 Agent 的技能目录。选择一种方式即可。

| 使用环境 | 安装命令 |
| --- | --- |
| Codex | `git clone https://github.com/Mdboer18/clinic-video-json.git "${CODEX_HOME:-$HOME/.codex}/skills/clinic-video-json"` |
| Claude Code | `git clone https://github.com/Mdboer18/clinic-video-json.git "$HOME/.claude/skills/clinic-video-json"` |
| 其他 Agent | 将仓库根目录放入该工具的技能目录，保留 SKILL.md 和所有子目录。 |

安装后开新会话。Codex 可输入 `$clinic-video-json`，其他工具按各自的技能调用方式使用。也可以从 GitHub 选择 **Code → Download ZIP**，解压后把最外层文件夹改名为 `clinic-video-json`。

## 先试 16 秒

在仓库根目录运行，独立模式仅需 Python 3.10+ 标准库。Windows 可用 `py -3` 代替 `python3`。

```sh
python3 -B scripts/build.py --standalone references/demo.json --trace --seconds 16 --output demo-project.json
```

预期得到《报时服务》两个分镜和诊位轨迹。输出文件如果已存在，请换一个新名字。

## 写自己的剧本

[16 秒示例](references/demo.json) 展示了如何交替使用主角和护士站。按[字段说明](references/draft.md)改写为草稿后，运行：

```sh
python3 -B scripts/build.py --faces
python3 -B scripts/build.py draft.json --seconds 300 --trace
python3 -B scripts/build.py draft.json --seconds 300 --output night.json
```

Agent 根据提示写剧情和查证资料，Python 脚本把草稿编成工程。分镜可写为 JSON 对象、数组或 JSONL。出处检查限于字段格式，医学判断须对照原文核实。

## 与工作台配合

- **独立模式**支持新建与修订 JSON、时长和字段检查、素材编号匹配及诊位追踪。仓库只含编号和标称秒数。生成的 JSON 引用接收方的本地素材库。
- **工作台模式**需要已有的值班片场及其依赖、授权图片与配对原声。将 `CLINIC_HOME` 设为可信工作台的绝对路径（含 Library 和 clinic-studio），可按本机音频时长和逐镜排版复核。加 `--publish` 可在本机 Projects 里新建工程。导出 MP4 在工作台完成。
- **切换环境**时可显式用 `--standalone`。若工作台使用自定义素材编号，请在对应的工作台模式中生成。

运行回归测试：`python3 -B -m unittest discover -s tests`。
