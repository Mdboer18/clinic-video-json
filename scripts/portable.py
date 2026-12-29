"""Portable project v1: no local Studio, image files or audio required."""
import math
import re

# Identifiers and clip lengths only. The project references media on the editor's machine.
FACES = {
    'f11': ['01 白金星光', 0],
    'f30': ['02 冰蓝笑脸', 0],
    'f50': ['03 黄色耳机', 15.318],
    'f70': ['04 橙色双眼', 15.447],
    'f95': ['05 蓝色大笑', 18.58],
    'f115': ['06 蓝色笑脸', 17.036],
    'f139': ['07 青绿笑脸', 16.672],
    'f158': ['08 绿色微笑', 14.474],
    'side9': ['09 橙色无语', 0],
    'f180': ['10 橙色皱眉', 14.375],
    'f198': ['11 粉色惊叫', 13.268],
    'side12': ['12 青色尖牙', 0],
    'side13': ['13 蓝色尖牙', 0],
    'side14': ['14 靛色双角', 0],
    'f225': ['15 紫色双角', 14.222],
    'f247': ['16 粉色尖牙', 15.475],
    'f268': ['17 红脸咬牙', 15.577],
    'f291': ['18 红脸怒吼', 25.571],
    'f329': ['19 棕色尖牙', 9.0],
    'f350': ['20 蓝色独角', 9.0],
    'side21': ['21 红色火焰', 0],
    'f375': ['22 赤红尖牙', 12.698],
    'f395': ['23 冰焰', 9.0],
    'f415': ['24 红色闪光', 9.0],
    'f438': ['25 骷髅', 9.0],
    'f454': ['26 暗红双眼', 9.0],
    'f464': ['27 白色牙齿', 0],
    'f480': ['28 红色眼睛', 13.805],
    'f497': ['29 灰色忧虑', 0],
    'f513': ['30 银灰圆眼', 8.0],
    'grid31': ['31 蓝色星光', 0],
    'grid32': ['32 红眼笑脸', 0],
    'grid33': ['33 歪嘴笑脸', 0],
    'grid34': ['34 红眼尖牙', 0],
    'grid35': ['35 暗影尖牙', 0],
    'f541': ['36 黑白笑脸', 0],
    'f550': ['37 灰白长脸', 0],
    'grid38': ['38 青色星环', 0],
    'grid39': ['39 青色笑脸', 0],
    'grid40': ['02 备选 冰蓝笑脸', 0],
    'f525': ['31 备选 蓝色星光', 0],
}
TEMPLATE = {
    "version": 1, "subtitle": "假如你今天在", "credit": "",
    "scenes": [dict.fromkeys(
        "id duration time level chapter slot face start volume title actor quote task explain reaction result tail closing proof url changes labels reset".split(), ""
    )],
}


def bank():
    return {key: {"name": name, "seconds": length} for key, (name, length) in FACES.items()}


def validkey(s):
    if not isinstance(s,str) or not re.fullmatch('[a-z0-9_-]{1,68}',s):raise ValueError('无效编号')
    return s

def check(episode,library,strict=True):
    def require(ok,msg):
        if not ok:raise ValueError(msg)
    def string(s,n=200):return isinstance(s,str) and len(s)<=n and '\x00' not in s
    def number(v):return type(v) in (int,float) and math.isfinite(v)
    def group(v,n):return isinstance(v,list) and len(v)==n and all(string(x) for x in v)
    require(episode.get('version')==1,'需要第 1 版工程')
    for k in ['name','header','dept','subtitle','credit']:
        require(string(episode[k],80),k+' 过长')
    require(episode['name'].strip() and episode['header'].strip(),'请填写片名和页眉')
    require(group(episode['labels'],12) and group(episode['board'],2),'请检查诊位名称')
    require(set(episode)==set(TEMPLATE) | {"name", "dept", "header", "board", "labels"}, '工程的顶层字段不完整，请核对顶层字段')
    scenes=episode['scenes']
    require(isinstance(scenes,list) and 1<=len(scenes)<=600,'场景数须在 1 到 600 之间')
    ids=set()
    for i,b in enumerate(scenes,1):
        def need(ok,msg):require(ok,'分镜 %02d：%s'%(i,msg))
        validkey(b['id'])
        need(b['id'] not in ids,'编号重复');ids.add(b['id'])
        need(type(b['reset']) is bool and type(b['closing']) is bool,'检查重置和结尾开关')
        need(isinstance(b['labels'],list),'诊位名需是数组')
        for key in ['actor','quote','task','explain','reaction','result','tail','url','title','time','level','chapter']:
            need(string(b[key],800 if key=='url' else 300),key+' 格式或长度不对')
        need(group(b['proof'],3),'依据字段应为三项')
        need(b['url']=='' or re.match('https?://[^/ ]+',b['url']),'出处链接应以 https:// 或 http:// 开头')
        need(not b['labels'] or group(b['labels'],12),'需要 12 个诊位名')
        need(type(b['slot']) is int and 0<=b['slot']<12,'请选择诊位')
        need(isinstance(b['changes'],dict),'请检查其他诊位')
        for slot,val in b['changes'].items():
            need(slot in map(str,range(12)) and group(val,2) and (not val[1] or val[1] in library),'其他诊位或表情缺失')
        need(number(b['duration']) and 1<=b['duration']<=120 and b['duration']*4==int(b['duration']*4),'时长限 1–120 秒，步长 0.25 秒')
        need(number(b['volume']) and 0<=b['volume']<=150,'音量范围 0–150')
        need(number(b['start']) and 0<=b['start']<=86400,'音频入点无效')
        need(isinstance(b['face'],str) and b['face'] in library and library[b['face']]['seconds']>0,'缺少配套表情或音乐，请先导入素材')
        need(b['start']<library[b['face']]['seconds']-.2,'音频入点过晚')
        if strict:
            need(b['quote'].strip(),'台词为空')
            need(len(b['time'])<=8 and len(b['level'])<=11 and len(b['actor'])<=16 and len(b['title'])<=8,'时钟、班次、人物或格子状态过长')
    return episode

def board(p,i):
    state={}
    for sc in p['scenes'][:i+1]:
        if sc.get('reset'):state.clear()
        for k,v in sc['changes'].items():
            if v[0]:state[int(k)]=v
            else:state.pop(int(k),None)
        state[sc['slot']]=[sc['title'],sc['face']]
    return state
