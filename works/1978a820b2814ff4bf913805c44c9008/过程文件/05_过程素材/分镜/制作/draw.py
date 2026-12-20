from pathlib import Path
import math
P=Path(__file__).resolve().parents[1]
K='#253738'; R='#c44e2e'; T='#167568'; G='#8e9485'; W='#fffbf2'; M='#c5e5da'; Y='#ffda94'; F='#f5c8af'
def path(d,c=K,f='none',w=4,dash=''):
 return f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>'
def box(x,y,w,h,f=W,c=K,r=10,sw=4):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{c}" stroke-width="{sw}"/>'
def circ(x,y,r,f=W,c=K,sw=4):
 return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{c}" stroke-width="{sw}"/>'
def at(s,x,y,z=1,rot=0):
 return f'<g transform="translate({x} {y}) rotate({rot}) scale({z})">{s}</g>'
def ar(x,y,u,v,b=0,c=T,d=''):
 X=(x+u)/2;Y=(y+v)/2+b
 return path(f'M{x} {y} Q{X} {Y} {u} {v}',c,w=5,dash=d)+at(path('M-15 -9L0 0L-15 9',c,w=5),u,v,1,math.degrees(math.atan2(v-Y,u-X)))
def shine(x,y,z=1):
 return at(path('M-24 2l-15 -14M-5 -8l-4 -23M14 -4l10 -17',R,w=6),x,y,z)
def ring(x,y,w,h,c=R):
 return f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" transform="rotate(-4 {x} {y})" stroke="{c}" stroke-width="5" fill="none"/>'
def face(k):
 hair=path('M-32 -12Q-41 -56 -1 -59Q42 -68 36 -14L25 -18L18 -37Q-2 -23 -29 -28Z',K,K)
 if k==1: hair=path('M-30 -2L-43 18Q-53 -58 -10 -58Q45 -72 44 17L26 15L27 -22L-5 -37Q-14 -24 -29 -21Z',K,K)
 return path('M-54 62Q-50 10 0 10Q51 11 54 62Z',K,[Y,F,M][k])+path('M-18 16L0 34L20 16')+box(-31,-48,62,61,W,K,24)+hair+path('M-13 -14v3M13 -14v3M-7 0q8 6 15 0')+((circ(-15,-13,12,'none')+circ(15,-13,12,'none')+path('M-3 -13h6M20 42h15v9H20Z')) if k==2 else '')
def paper(f=W):
 return path('M-45 -57H20L45 -32V57H-45Z',K,f)+path('M20 -55v24h24M-27 -13h51M-27 6h42M-27 26h24',T)
def slider():
 return box(-50,-63,100,126)+path('M-31 -32h62M-31 0h62M-31 32h62')+circ(13,-32,9,M)+circ(-14,0,10,R)+circ(20,32,9,Y)
def stack():
 return path('M-55 -31L0 -55L55 -31V29L0 56L-55 29Z',K,Y)+path('M-55 -31L0 -5L55 -31M0 -5V56M-29 -42L26 -17V5L38 -1V-23L-17 -47',K,F)+path('M-39 10l19 9',R)
def chip():
 return ''.join(path(f'M{x} -56v16M{x} 40v16M-56 {x}h16M40 {x}h16') for x in [-27,-9,9,27])+box(-43,-43,86,86,M)+box(-25,-25,50,50,W,K,5)+circ(-14,-14,4,T,T)
def wrench():
 return path('M13 -22Q4 -54 38 -53L22 -36L36 -21L53 -39Q59 -5 27 -6L-27 51Q-42 61 -53 48Q-61 33 -46 24Z',K,M)+circ(-39,37,6)
def phone():
 return box(-40,-66,80,132)+box(-30,-48,60,90,M,K,4,3)+path('M-10 -57h20M-5 54h10')+path('M-13 -21l32 18L-13 15Z',K,W)
def bubble():
 return path('M-50 -36Q-1 -49 46 -36Q74 -6 47 20L10 26L-13 46L-12 26L-48 22Q-71 0 -50 -36Z',K,M)+path('M-24 -6h1M0 -6h1M24 -6h1',T,w=8)
def screen():
 return box(-66,-46,132,84)+path('M-12 40v15M12 40v15M-30 56h60M-64 -24H64M-51 -35h2M-37 -35h2')+box(-48,-10,42,32,M,T,3)+path('M10 -6h37M10 11h23',K)
def model():
 pts=[(-42,-25),(-42,27),(0,-47),(0,0),(0,47),(42,-25),(42,27)]
 return ''.join(path(f'M{x} {y}L{a} {b}',T,w=3) for x,y in pts for a,b in pts if a-x==42)+''.join(circ(x,y,10,Y if x==0 else W) for x,y in pts)
def lens():
 return circ(0,0,33,'none',R,6)+path('M23 24L56 57',R,w=11)+path('M-21 -10Q-19 -21 -9 -23',T, w=3)
def house():
 return path('M-65 -15L0 -63L65 -15M-52 -18V56H52V-18',K,W)+box(-16,4,32,51,M,K,1)+path('M7 32h1',K,w=6)
def envelope():
 return box(-53,-34,106,68,Y)+path('M-49 -29L0 7L49 -29M-49 28L-18 0M49 28L19 0')
def tick():
 return circ(0,0,37,M,T)+path('M-17 0L-5 13L18 -13',T,w=7)
def horn():
 return path('M-36 9L-20 48H1L-13 5Z',K,Y)+path('M-51 -16H-15L39 -43V44L-15 17H-51Z',K,F)+path('M-15 -15V16M51 -22l12 -9M54 0h17M51 22l12 9',R)
def shield():
 return path('M0 -55Q19 -37 46 -36Q53 25 0 59Q-53 25 -46 -36Q-19 -37 0 -55Z',K,M)+path('M-19 -1l13 16L22 -14',T,w=7)
def calendar():
 return box(-58,-48,116,102)+path('M-58 -20h116M-32 -58v21M31 -58v21')+''.join(box(x,y,15,14,R if x==12 and y==-7 else M,K,3,2) for x in [-42,-15,12] for y in [-7,18])
def toolbox():
 return box(-72,-22,144,77,Y)+path('M-27 -24v-19h54v19M-71 10H71')+box(-12,-3,24,25)
def rack():
 return ''.join(box(-61,y,122,38,M if y==0 else W)+path(f'M-45 {y+18}h2M-25 {y+18}h2',T,w=7)+path(f'M9 {y+18}h35') for y in [-42,0,42])
def bot():
 return path('M0 -43v-19M-57 3H57',K,w=9)+box(-49,-42,98,86,M,K,21)+path('M-21 -9v7M21 -9v7M-12 18H12',K,w=8)+circ(0,-64,7,Y)
icons={'p':face(0),'c':face(1),'e':face(2),'box':stack(),'horn':horn(),'tool':wrench(),'guard':shield(),'talk':bubble(),'phone':phone(),'house':house(),'mail':envelope(),'dial':slider(),'doc':paper(),'note':paper(Y),'net':model(),'screen':screen(),'chip':chip(),'lens':lens(),'cal':calendar(),'bag':toolbox(),'rack':rack(),'bot':bot(),'ok':tick()}
def I(k,x,y,z=1,rot=0):return at(icons[k],x,y,z,rot)
def triangle():
 return [I('box',360,177,1.15),I('horn',129,125,1.2,-12)+ar(214,138,275,168,-14),I('tool',578,126,1.2)+ar(507,156,443,178,-16),I('guard',360,311,1)+path('M235 229Q360 272 485 229',T)+shine(357,86)]
def art(n):
 if n==1:return triangle()
 if n==2:return [I('phone',107,115,1.05,-9)+I('talk',199,79,.57),''.join(at(box(-9,-16,18,32,M,K,8)+box(-8,21,16,9,K,K,3),x,y,.83,55) for x,y in [(81,309),(138,326),(166,271),(217,287)]),ar(205,133,373,187,-17)+ar(259,274,374,212,25)+I('house',470,187,1.42)+path('M475 228h1',R,w=10),ar(489,241,572,258,56)+I('mail',621,227,.97,-9)+shine(600,163)]
 if n==3:
  import re
  raw=[(P.parent/'B-roll治理/设计样例'/f'步{i}.svg').read_text().split('stroke-linejoin="round">')[1].split('</g>')[0] for i in range(1,5)]
  return [at('<g stroke="#27343a" stroke-width="5">'+s[len(raw[i-1]) if i else 0:]+'</g>',0,20) for i,s in enumerate(raw)]
 if n==4:return [I('dial',136,185,1.45)+ar(225,163,360,103,-56),I('dial',454,104,.95)+ring(442,104,36,21)+I('ok',574,100,.73),ar(225,230,356,290,53)+I('doc',425,298,1.04,-13),box(489,259,151,81,W,T)+box(503,272,44,53,M)+box(554,272,31,53,Y)+path('M595 272h31v53h-31Z',R,w=3,dash='6 5')]
 if n==5:return [box(104,260,247,32,Y)+path('M127 295v45M328 295v45'),I('box',226,191,1.19),path('M171 75L86 250M258 76L373 250',R,w=4,dash='9 8')+box(173,48,85,30,F)+I('p',552,252,1.35),I('talk',557,101,1.06)+ar(475,96,335,140,-40)+path('M498 271L450 224L433 175M426 174l-9 -12M434 171l4 -17',K,w=6)]
 if n==6:return [box(267,215,186,21,Y)+path('M293 239v53M428 239v53')+circ(293,308,11)+circ(428,308,11),I('box',360,155),I('tool',588,145)+ar(469,230,567,209,30),I('horn',124,141)+ar(246,230,145,212,31,R,'10 8')+path('M54 234v69h151v-54',G,w=4,dash='8 7')]
 if n==7:return [I('phone',347,194,1.86),I('cal',131,263,1.05,-8)+ar(204,250,251,227),I('c',132,96,1.08)+ar(208,102,254,135),I('doc',564,206,1.3,10)+ar(448,185,493,175,-14)+shine(590,108)]
 if n==8:
  folder=lambda x,y,c:at(path('M-117 -66h89l25 24h120V81h-234Z',K,c),x,y)
  return [folder(205,190,Y)+I('p',168,184,.74),folder(516,212,M)+I('cal',555,217,.76),I('cal',360,198,1.4),ring(386,201,31,23)+shine(372,94)]
 if n==9:
  q=lambda x,y,w,h,c,d='':path(f'M{x} {y}h{w}v{h}h-{w}Z',c,w=4,dash=d)
  return [I('talk',230,119)+I('tool',472,117,.9)+I('horn',225,281,.93)+I('cal',477,279,.91)+q(105,45,504,310,G,'8 9'),path('M127 194H583',R,w=5),q(118,56,478,132,T)+shine(645,95,.78),q(123,211,474,128,G,'10 9')+path('M97 253l-33 -21M616 276l38 17',R)]
 if n==10:return [I('c',112,107)+I('p',116,292)+I('talk',198,75,.55),I('e',599,110)+I('note',526,127,.62,10),ar(199,142,305,210)+ar(205,294,300,268)+I('mail',356,219,.94,-8)+path('M273 248L289 301H443L460 248Z',K,M),I('phone',603,293,.83)+ar(536,268,471,259,19)+ar(497,171,415,213,-12)+shine(349,152)]
 if n==11:return [path('M73 302H650',G)+ar(586,302,662,302,0,G)+I('box',567,167)+I('talk',624,74,.6),I('box',356,233,1.05)+ar(526,225,429,255,54),I('doc',134,160,1.1,-9)+I('e',229,86,.68)+path('M106 191l48 -8',R,w=5,dash='6 6'),ar(180,222,277,255,56)+shine(362,148)+ring(356,233,80,67)]
 if n==12:
  return [''.join(box(x,y,115,82,W,K)+path(f'M{x+18} {y+19}l{k} 15l-{k} 22',T) for x,y,k in [(55,43,15),(85,159,28),(54,277,20)]),''.join(box(x+58,y+19,39,42,Y,R,6) for x,y in [(55,43),(85,159),(54,277)]),''.join(ar(x,y,318,197,b) for x,y,b in [(168,77,0),(211,197,0),(168,322,0)])+box(335,154,89,89,Y,R,9),ar(441,197,504,197)+I('box',590,194,1.31)+shine(597,99)]
 if n==13:return [I('c',579,111)+path('M246 174v103H470V174',T,w=7),I('box',116,150,1.15)+ar(198,149,285,184,-27)+I('box',358,194),box(419,174,30,74,F,R)+path('M433 189v41',R)+circ(433,207,7),ar(477,249,570,219,50)+I('ok',610,245,.85)+shine(373,102)]
 if n==14:return [box(62,68,420,268)+path('M62 121H481M108 49v38M422 48v39'),I('tool',128,177,.55)+box(186,159,254,32,M,T),I('net',128,261,.61)+box(186,245,143,32,Y)+path('M363 131V321',R,w=5,dash='9 7'),I('doc',600,178,1.1,7)+I('ok',621,250,.79)+ar(498,204,538,171)]
 if n==15:return [I('box',118,151,1.16)+ar(201,176,284,214,-19),I('rack',374,170,1.3)+shine(371,84),I('tool',603,179,1.15)+path('M456 237Q531 320 601 247',T,w=6)+circ(532,278,11,Y)]
 if n==16:return [I('bag',185,272,1.4)+I('bag',530,272,1.4),''.join(I(k,x+o,141,.63) for x in [185,530] for k,o in [('screen',-54),('lens',42)]),ring(129,141,56,49)+shine(126,90),ring(577,141,52,50)+shine(573,90)]
 if n==17:return [I('box',363,199,1.16),''.join(I(k,x,y,.91) for k,x,y in [('p',122,98),('c',115,291),('e',605,96),('p',606,296)]),I('screen',245,87,.65)+I('tool',220,305,.63)+I('bot',486,85,.62)+I('lens',478,290,.66),ar(223,252,295,223)+ar(498,136,439,171)+path('M245 137Q312 351 448 271',R,w=4,dash='8 9')+shine(354,106)]
 if n==18:return [I('net',356,194,1.48),I('doc',98,136,1,-15)+I('note',134,199,.97,4)+ar(198,203,265,195),ar(441,164,557,133,-70)+I('ok',604,159)+ar(578,223,440,238,77),I('lens',356,194,1.28)+shine(348,78)]
 if n==19:return [circ(590,104,57,W,T)+circ(590,104,36,W,T)+circ(590,104,14,R,R),I('bot',118,232,1.1)+ar(191,221,518,107,-39,T,'10 12'),I('note',178,97,.69,-12)+path('M187 144l30 43',G),ar(209,221,590,305,90,R)+circ(611,304,9,F,R)+path('M613 180v93',G,w=3,dash='6 8')]
 if n==20:return [I('net',111,131),ar(177,147,231,180)+box(251,95,225,174)+path('M251 133H476M277 114h1M296 114h1',K,w=6)+I('net',361,198,.86),I('dial',598,196,1.09)+ar(492,189,529,189),ring(582,196,35,20)+ar(576,282,373,290,106)+shine(355,75)]
 if n==21:return [path('M186 190h91v-22h36v53h-36v-18h-91',K,Y)+path('M536 177h-75v41h75M465 190h-19M465 207h-19',T),I('net',113,197,1.2)+I('chip',606,195,1.23),path('M320 148H443V246H320V215H339V178H320Z',K,M)+path('M358 182h54M358 206h35',T),I('lens',381,197,1.17)+ar(339,124,375,94)+I('chip',448,76,.63)]
 if n==22:return [I('box',114,263,1.14)+path('M107 252v65',R,w=7),I('house',115,95,.92)+ar(192,226,266,194),I('doc',312,160,.86,-10)+I('box',379,223,.83)+path('M373 214v50',R,w=6),I('lens',373,220,1.1)+ar(446,226,511,207)+box(528,76,137,249)+path('M528 164H665M528 246H665')+I('box',595,202,.66)+path('M592 197v39',R,w=5)]
 if n==23:
  a=triangle();return [''.join(a[:3]),a[3]]
def svg(s):
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 405" width="720" height="405"><rect width="720" height="405" fill="'+W+'"/><g fill="none" stroke-linecap="round" stroke-linejoin="round">'+s+'</g></svg>'
if __name__=='__main__':
 for n in range(1,24):
  import revise; stages=revise.revise(n,art(n))
  for i in range(len(stages)):
   (P/'线稿'/f'L{n:02}-{i+1}.svg').write_text(svg(''.join(stages[:i+1])))
