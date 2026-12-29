#!/usr/bin/env python3
"""Build an editable Studio project without encoding a movie or replacing a project."""
import argparse
import json
import math
import os
from pathlib import Path
import secrets
import sys
import wave

# Also work with isolated Python (-I), which omits the script directory.
sys.path.insert(0, str(Path(__file__).resolve().parent))


def locate(standalone):
    if standalone:
        return None
    override = os.environ.get("CLINIC_HOME")
    if override:
        root = Path(override).expanduser().resolve()
    else:
        # Both the source tree and the Codex installation have a sibling clinic-studio.
        studio = Path(__file__).absolute().parents[2] / "clinic-studio"
        root = studio.resolve().parent
    if not (root / "Library/eyes/bank.json").is_file() or not (root / "clinic-studio/scripts/render.py").is_file():
        if override:
            raise ValueError("请将 CLINIC_HOME 设为可信工作台的根目录，或用 --standalone 独立生成。")
        return None
    os.environ["CLINIC_HOME"] = str(root)
    sys.path.insert(0, str(root / "clinic-studio/scripts"))
    return root


def expand(raw, template):
    if not isinstance(raw.get("scenes"), list):
        raise ValueError("输入应为分镜数组或含 scenes 的工程对象")
    if not all(isinstance(raw.get(k), str) and raw[k].strip() for k in ("dept", "name")):
        raise ValueError("请在工程中填写 dept 和 name，或使用 --dept 和 --name")
    dept = raw["dept"]
    project = dict(template)
    project.update(header=dept+"值班", board=[dept+"病区", dept+"急诊 · 院内会诊"],
                   labels=[f"{n:02d}号" for n in range(1, 7)] +
                          ["急诊01号","急诊02号","急诊03号","会诊01号","家属区","会诊02号"])
    project.update(raw)
    if not isinstance(project["board"], list) or len(project["board"]) != 2:
        raise ValueError("board 需要上下两个表头")
    project["scenes"] = []
    keys = template["scenes"][0]
    for i, row in enumerate(raw["scenes"], 1):
        if not isinstance(row, dict):
            raise ValueError(f"分镜 {i} 需要 JSON 对象")
        extra = set(row) - set(keys)
        if extra:
            raise ValueError(f"分镜 {i} 有未知字段：{sorted(extra)}")
        if "face" in row and not isinstance(row["face"], str):
            raise ValueError(f"分镜 {i} 的 face 必须是素材编号字符串")
        scene = dict.fromkeys(keys, "")
        scene.update(id=f"cut{i:04d}", time="08:00", level=project["board"][0], chapter="值班",
                     slot=0, duration=8, start=0, volume=100, changes={}, reset=False,
                     labels=[], proof=["", "", ""], closing=False, title="接诊")
        scene.update(row)
        project["scenes"].append(scene)
    return project


def validate(p, media, target, lib, trace):
    if lib is None:
        from portable import board, check
    else:
        from seed import board, check
        from render import compose
    check(p, media)
    seconds = sum(s["duration"] for s in p["scenes"])
    if target is not None and (not math.isfinite(target) or seconds != target):
        raise ValueError(f"实际 {seconds:g} 秒，目标 {target:g} 秒。请调整分镜时长。")
    view = dict(p, _media=media)
    lengths = {}
    refs = set()
    for index, scene in enumerate(p["scenes"], 1):
        key = scene["face"]
        try:
            if trace:
                labels = scene["labels"] or p["labels"]
                state = board(p, index - 1)
                cells = [f"{labels[k]}={status}" for k, (status, _) in sorted(state.items())]
                print(f"{index:02d} {scene['time']} {scene['actor']} | " + " · ".join(cells))
            if key not in lengths:
                lengths[key] = media[key]["seconds"]
                if lib is not None:
                    with wave.open(str(lib / (key + ".wav")), "rb") as src:
                        if src.getparams()[:3] != (1, 2, 44100):
                            raise ValueError("音频格式应为单声道 44.1 kHz PCM16")
                        lengths[key] = min(src.getnframes() / 44100, lengths[key])
            if scene["start"] + scene["duration"] > lengths[key] + .001:
                raise ValueError(f"{key} 原声不足，请缩短分镜、提前入点或拆镜")
            if any(scene["proof"]) or scene["url"]:
                if not all(x.strip() for x in scene["proof"]) or not scene["url"]:
                    raise ValueError("出处镜需同时填写三项 proof 和原文 url")
                refs.add(scene["url"])
            if lib is not None:
                compose(view, index-1)
        except (ValueError, OSError, KeyError, wave.Error) as err:
            raise ValueError(f"分镜 {index}：{err}") from err
    print(f"{p['name']} · {len(p['scenes'])} 镜 · {seconds:g} 秒 · {len(lengths)} 组原声 · {len(refs)} 个出处链接")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", nargs="?", type=Path)
    parser.add_argument("--faces", action="store_true", help="列出素材及配套原声时长")
    parser.add_argument("--name")
    parser.add_argument("--dept")
    parser.add_argument("--seconds", type=float, help="精确目标时长")
    parser.add_argument("--trace", action="store_true", help="逐镜列出继承后的诊位状态")
    parser.add_argument("--output", type=Path, help="写入指定的新 JSON 文件")
    parser.add_argument("--publish", action="store_true", help="将工程另存到本机 Projects")
    parser.add_argument("--standalone", action="store_true", help="使用内置编号表，仅读写 JSON")
    args = parser.parse_args()
    studio = locate(args.standalone)
    if studio:
        from seed import bank, atomic, LIB, PROJECTS
        template = json.loads((LIB / "example.json").read_text(encoding="utf-8"))
        template["credit"] = ""  # A private sample is not a source of credits.
        print("工作台模式：本地原声与排版校验")
    else:
        if args.publish:
            parser.error("--publish 需要已连接的工作台。独立模式请使用 --output。")
        from portable import bank, TEMPLATE
        LIB = PROJECTS = None
        template = TEMPLATE
        print("独立模式：按素材编号和标称时长校验，未检查本地媒体或排版。")
    media = bank()
    if args.faces:
        if studio:
            print("工作台", studio)
        for key, entry in media.items():
            if not entry.get("alias"):
                print(key, entry["name"], f'{entry["seconds"]} 秒' if entry["seconds"] else "仅旁格")
        return
    if not args.draft:
        parser.error("请提供分镜文件或使用 --faces")
    dest = args.output
    if dest and (dest.suffix.lower() != ".json" or dest.exists() or dest.is_symlink()):
        parser.error("--output 需要一个尚不存在的 .json 文件")
    text = args.draft.read_text(encoding="utf-8-sig")
    if args.draft.suffix.lower() == ".jsonl":
        raw = [json.loads(line) for line in text.splitlines() if line.strip()]
    else:
        raw = json.loads(text)
    if isinstance(raw, list):
        raw = {"scenes": raw}
    if not isinstance(raw, dict):
        raise ValueError("脚本需为工程对象或分镜数组")
    for k in ("name", "dept"):
        if getattr(args,k):
            raw[k] = getattr(args, k)
    episode = expand(raw, template)
    validate(episode, media, args.seconds, LIB, args.trace)
    if dest:
        if PROJECTS is not None and dest.resolve().is_relative_to(PROJECTS):
            parser.error("请用 --publish 写入工作台，--output 用于工程目录外的交付副本")
        with dest.open("x", encoding="utf-8") as f:
            json.dump(episode, f, ensure_ascii=False, allow_nan=False, indent=2)
        print("JSON", dest.resolve())
    if args.publish:
        path = PROJECTS / ("film-" + secrets.token_hex(8) + ".json")
        atomic(path, episode)
        print("工作台", path)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, wave.Error) as e:
        sys.exit(f"工程生成失败：{e}")
