"""周复盘图文样稿：本期原帧、可追溯重绘和一张 AI 概念配图。"""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

ASSETS = Path(__file__).resolve().parent
ROOT = ASSETS.parent
WORK = ROOT.parent.parent
WORKSPACE = next(p for p in ROOT.parents if (p / 'AGENTS.md').is_file())
sys.path.insert(0, str(WORKSPACE / 'jacob-convert/scripts'))
from cards import make_preview
from review import copy_markdown

S = 2
W, H = 1080, 1440
PAPER, INK, GREEN, LIME, MUTED = '#F5F3E9', '#172E28', '#153C33', '#D6EC79', '#667268'
FONT = '/System/Library/Fonts/Hiragino Sans GB.ttc'


def font(size):
    return ImageFont.truetype(FONT, round(size * S))


class Page:
    def __init__(self, number, section, dark=False):
        self.dark = dark
        self.im = Image.new('RGB', (W*S, H*S), GREEN if dark else PAPER)
        self.d = ImageDraw.Draw(self.im)
        self.fg = PAPER if dark else INK
        self.text(76, 62, 'JACOB  /  第一周复盘', 23, LIME if dark else GREEN)
        self.text(840, 62, f'0{number} / 07', 23, LIME if dark else GREEN)
        self.line((76, 112, 1004, 112), '#426258' if dark else '#C7CEC1')
        self.text(76, 151, section, 24, LIME if dark else MUTED)
        self.line((76, 1327, 1004, 1327), '#426258' if dark else '#C7CEC1')
        self.text(76, 1352, 'AI 做自媒体 · 第一周记录', 20, LIME if dark else MUTED)
        self.text(836, 1352, 'JACOB', 20, LIME if dark else MUTED)

    def text(self, x, y, value, size=36, fill=None, spacing=1.3):
        f = font(size)
        lines = value.split('\n')
        for i, line in enumerate(lines):
            if x + self.d.textlength(line, font=f)/S > 1012:
                raise ValueError(f'文字过宽：{line}')
            self.d.text((round(x*S), round((y+i*size*spacing)*S)), line,
                        font=f, fill=fill or self.fg, anchor='lt')
        return len(lines)*size*spacing

    def line(self, box, color, width=1):
        self.d.line(tuple(round(v*S) for v in box), fill=color, width=round(width*S))

    def rect(self, box, fill, radius=20):
        self.d.rounded_rectangle(tuple(round(v*S) for v in box), radius=round(radius*S), fill=fill)

    def photo(self, path, box):
        with Image.open(path) as original:
            img = original.convert('RGB')
        x0,y0,x1,y1 = box
        img = ImageOps.contain(img, (round((x1-x0)*S), round((y1-y0)*S)), Image.Resampling.LANCZOS)
        self.im.paste(img, (round(x0*S)+(round((x1-x0)*S)-img.width)//2,
                            round(y0*S)+(round((y1-y0)*S)-img.height)//2))

    def save(self, name):
        out = ROOT / '卡片' / name
        out.parent.mkdir(parents=True, exist_ok=True)
        self.im.resize((W,H), Image.Resampling.LANCZOS).save(out)
        return out


def crop(at, box, name):
    path = ASSETS / '原帧' / f'f_{at:012.6f}.png'
    with Image.open(path) as im:
        im.crop(box).save(ASSETS / name)
    return ASSETS / name


def main():
    generated = ASSETS / 'AI概念配图.png'
    if not generated.is_file():
        raise SystemExit('等待 AI概念配图.png 保存到本期素材目录')
    stats = crop(8, [20,110,460,273], '平台记录局部.png')
    gallery = crop(216, [10,10,860,780], '十二款封面局部.png')
    skills = crop(264, [34,146,850,298], '工具清单局部.png')
    paths = []

    p = Page(1, '从零开始，把流程跑一遍')
    p.photo(generated, (0,0,1080,1440))
    p.rect((0,0,1080,402), PAPER, 0)
    p.text(76,65,'JACOB  /  第一周复盘',23,GREEN)
    p.text(76,129,'AI 做自媒体',88,INK)
    p.text(76,247,'第一周，发了 4 篇',72,INK)
    p.rect((58,1137,1022,1320),GREEN,26)
    p.text(94,1172,'7000+',94,LIME)
    p.text(565,1184,'全网播放',35,PAPER)
    p.text(565,1240,'6 个平台 · 近 300 次互动',24,PAPER)
    p.rect((58,1338,1022,1402),PAPER,14)
    p.text(82,1357,'AI 概念配图 · 数据为第一周记录',24,GREEN)
    paths.append(p.save('01_第一周.png'))

    p = Page(2,'01  /  平台表现')
    p.text(76,225,'东边不亮，\n西边亮。',83)
    p.text(76,469,'同一批内容，平台表现差别很大',32,MUTED)
    p.rect((60,558,1020,975),'#FFFFFF',24)
    p.photo(stats,(84,602,996,940))
    p.text(76,1027,'抖音只发出 1 篇，拿到 3000 多播放。',32)
    p.text(76,1085,'小红书 1 篇表现较好，另外 3 篇只有几十浏览。',29)
    p.text(76,1210,'本期白板记录局部；平台原因仍是个人观察。',24,MUTED)
    paths.append(p.save('02_平台差异.png'))

    p = Page(3,'02  /  制作耗时',True)
    p.text(76,225,'从约 30h 到 3h',84)
    p.text(76,365,'第一篇里，还算上了从零搭流程的时间。',31,LIME)
    for i,(value,label) in enumerate([(30,'第一篇 · 搭流程'),(8,'第二篇 · 反复微调'),(4,'第三篇'),(3,'第四篇')]):
        y = 510 + i*162
        p.text(76,y,label,28,PAPER)
        p.rect((76,y+58,76+800*(value/30),y+94),LIME if i==3 else '#8BAF9C',6)
        p.text(906,y+44,('≈' if i==0 else '')+str(value)+'h',35,PAPER)
    p.text(76,1180,'工具有了轮廓，熟练和微调也需要时间。',31,PAPER)
    p.text(76,1250,'数据重绘 · 第一周单篇制作总耗时估算',22,LIME)
    paths.append(p.save('03_耗时变化.png'))

    p = Page(4,'03  /  封面尝试')
    p.text(76,222,'把封面风格\n做出更多变化',67)
    p.photo(gallery,(58,440,1022,1260))
    p.text(76,1280,'本期展示的 12 款 AI 封面样例',22,MUTED)
    paths.append(p.save('04_封面变化.png'))

    p = Page(5,'04  /  工具进度')
    p.text(76,225,'工具能用了，\n还得继续磨。',77)
    p.rect((60,523,1020,775),'#FFFFFF',22)
    p.photo(skills,(84,552,996,745))
    p.text(76,818,'复盘时的工具清单局部 · 进度为个人估计',24,MUTED)
    p.rect((76,930,1004,1100),LIME,22)
    p.text(108,967,'剪辑和口播，仍要反复微调。',37,GREEN)
    p.text(108,1035,'发布这一步，也还需要我手动上传。',29,GREEN)
    p.text(76,1215,'有了工具的基本轮廓，不等于整条流程已经完成。',28,MUTED)
    paths.append(p.save('05_工具进度.png'))

    p = Page(6,'05  /  现在怎么做',True)
    p.text(76,225,'先把流程\n一点点接起来',72)
    nodes=[('01','白板理思路','在 Excalidraw 上画流程和内容'),
           ('02','试讲，再改稿','录音、回放、提取稿子，反复几轮'),
           ('03','交给剪辑工具','Skill + ChatCut，再检查和微调'),
           ('04','适配后手动发布','整理画幅、片长和封面，逐个平台上传')]
    for i,(num,title,note) in enumerate(nodes):
        y=480+i*180
        p.rect((76,y,1004,y+145),'#244E42',18)
        p.text(104,y+32,num,29,LIME)
        p.text(188,y+24,title,37,PAPER)
        p.text(188,y+86,note,25,'#D4DDD0')
        if i<3:
            p.line((138,y+151,138,y+174),LIME,2)
    p.text(76,1240,'关系示意 · 第一周制作流程',22,LIME)
    paths.append(p.save('06_制作流程.png'))

    p = Page(7,'06  /  下一周的打算')
    p.text(76,225,'先把变化\n做出来。',85)
    tasks=[('01','封面多试几种','保留更多视觉选择，不总用同一种样式。'),
           ('02','表达换些形式','除了白板，也尝试 PPT、HTML。'),
           ('03','选题贴近实际经验','多讲自己做过的事，新账号继续积累。')]
    for i,(num,title,note) in enumerate(tasks):
        y=502+i*210
        p.text(76,y,num,39,GREEN)
        p.text(174,y,title,45,INK)
        p.text(174,y+84,note,28,MUTED)
        p.line((76,y+158,1004,y+158),'#C7CEC1')
    p.text(76,1195,'关系示意 · 这是下周计划，还不是已验证的结果。',25,GREEN)
    paths.append(p.save('07_下周计划.png'))

    make_preview(paths,ROOT/'00_预览总表.png')
    source_video='../../05_过程素材/08_视频预览与小样/底片_无字幕无进度条_周复盘.mp4'
    source_script='../../01_稿件/剪辑稿.md'
    data=[('第一周','generated','素材/AI概念配图.png',None,None,'AI 概念配图'),
          ('平台差异','video_crop','素材/平台记录局部.png',8,[20,110,460,273],''),
          ('耗时变化','diagram','卡片/03_耗时变化.png',None,None,'数据重绘'),
          ('封面变化','video_crop','素材/十二款封面局部.png',216,[10,10,860,780],''),
          ('工具进度','video_crop','素材/工具清单局部.png',264,[34,146,850,298],''),
          ('制作流程','diagram','卡片/06_制作流程.png',None,None,'关系示意'),
          ('下周计划','diagram','卡片/07_下周计划.png',None,None,'关系示意')]
    items=[]
    for i,(name,kind,image,at,box,badge) in enumerate(data,1):
        files=[source_script]
        if kind=='video_crop':
            files += [source_video,f'素材/原帧/f_{at:012.6f}.png']
        if kind=='generated':
            files += ['素材/AI概念配图.png','素材/AI概念配图_提示词.txt']
        item={'name':name,'type':'shot','image':image,'headline':[],
              'visual_kind':kind,'source':{'files':files,'note':'本期原帧局部或根据原稿重新编排，详见制作说明；不作为独立平台后台证据。'},
              'review':{key:False for key in ('no_video_ui','key_content_complete','mobile_readable')}}
        if at is not None:
            item['source'].update(at=at,original_crop=box)
        if badge:
            item['badge']=badge
        items.append(item)
    body='''第一周用 AI 做自媒体，我发了 4 篇内容，试了 6 个平台。全网 7000 多次播放、接近 300 次互动。整体感受就是：东边不亮西边亮。

抖音的 4 篇里，有 3 篇没发出去。剩下那一篇反而拿到了 3000 多次播放。小红书也是一篇表现还可以，另外三篇只有几十个浏览。B站和 YouTube 都是新号，数据还很少，只能继续发、继续积累。

时间上的变化更明显。第一篇花了将近 30 个小时，第二篇 8 小时，第三篇 4 小时，第四篇 3 小时。第一篇还算上了我从零研究口播稿、剪辑、发布和 ChatCut 的时间。第二篇虽然有了工具的轮廓，剪辑和稿子依然需要反复微调。

现在的做法是，想到选题先在 Excalidraw 上画流程和要点，再录音、回放、改稿，反复两三轮。视频交给 Skill 和 ChatCut 剪辑，最后适配不同平台的画幅、片长和封面。熟悉之后，单篇能做到三四个小时左右。

不过，工具能用和流程完成，还是两回事。发布材料能整理了，上传目前还得我自己打开各个平台去做。夜间自动剪辑、定时发布是接下来想继续尝试的方向。

下一周，我想先增加封面和内容形式的变化。除了白板，也试试 PPT、HTML；选题更贴近自己实际做过的事。封面重复是不是影响推荐，我现在还只是猜测，先把变化做出来，再看数据。

第一周算是把基础搭起来了。接下来希望一边继续发，一边把这条流程磨得更顺。'''
    spec={'label':'周复盘','signature':'JACOB','renderer':'素材/制作样稿.py',
          'copy':{'title':'AI做自媒体第一周，4篇7000多播放','body':body,'tags':['#AI工具','#自媒体复盘','#内容创作','#工作流']},
          'copy_review':{key:False for key in ('voice_preserved','facts_checked','no_invented_experience','standalone')},
          'cards':items}
    (ROOT/'卡片内容.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (ROOT/'文案.md').write_text(copy_markdown(spec['copy']),encoding='utf-8')
    print('完成 7 张组图、预览和文案')


if __name__=='__main__':
    main()
