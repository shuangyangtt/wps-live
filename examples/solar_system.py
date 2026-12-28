"""炫技片：太阳系。一页一页做，每页由 20 个鼠标一起完成，最后自动全屏放映。
用法：wps-live demo [倒计时秒数] [输出.pptx]"""
import math, os, random, sys, time
from wpslive import Swarm
out = sys.argv[1]; show = '--不放映' not in sys.argv
A = os.path.dirname(os.path.abspath(__file__)) + '/assets/planets/'
W, G, M = 'FFFFFF', 'C9D2E3', '8D99AE'
RATIO = {'sun': 720/1100, 'saturn': .42}
N = dict(mercury='水星', venus='金星', earth='地球', mars='火星', jupiter='木星', saturn='土星', uranus='天王星', neptune='海王星')
KM = dict(mercury=4879, venus=12104, earth=12756, mars=6792, jupiter=142984, saturn=120536, uranus=51118, neptune=49528)
C = dict(mercury='B8B2A7', venus='F2C46D', earth='5AA9FF', mars='FF7A4D', jupiter='E8B07A', saturn='F0D9A0', uranus='8FE3E8', neptune='5B8CFF')
for i in range(int(os.environ.get('WAIT', 0)), 0, -1): print(i, end=' ', flush=True); time.sleep(1)
d = Swarm(1, 20, overview=False, bg='05070D'); P = 1; random.seed(7)
def done(last=False):
    global P
    d.run(keep=not last); time.sleep(.5)
    if not last: d.new_page(); P += 1
def T(x, y, w, h, t, size=18, c=G, **k): d.add(P, 'box', x, y, w, h, t, size, c, **k)
def S(x, y, w, h, **k): d.add(P, 'shape', x, y, w, h, **k)
def ball(n, cx, cy, dia, big=False, **k):
    w = dia / RATIO.get(n, .88); d.add(P, 'pic', A + ('' if big else 's/') + n + '.png', cx-w/2, cy-w/2, w, w, N.get(n, {'sun': '太阳', 'moon': '月球'}.get(n)), name='!!'+n if k.pop('morph', True) else None, **k)
def stars(jobs, n, keep):
    """撒星星：每件活是相邻的几颗"""
    pts = []
    while len(pts) < jobs*n:
        x, y = random.uniform(.5, 33.2), random.uniform(.5, 18.3)
        if keep(x, y): pts.append((x, y, random.choice((.06, .08, .08, .12, .18)), random.choice(('FFFFFF', 'BFD4FF', 'FFE3B8'))))
    while pts:
        a = pts.pop(); pts.sort(key=lambda q: -math.hypot(q[0]-a[0], q[1]-a[1])); d.add(P, 'stars', [a]+[pts.pop() for _ in range(min(n-1, len(pts)))], pri=-1)

# ---------- 封面 ----------
CX, CY = 16.93, 12.2; d.add(P, 'bg', A+'bg.jpg')
rx = [4.3, 5.7, 7.2, 8.8, 10.9, 13.0, 14.7, 16.1]; ang = [200, -28, 150, 35, 215, -38, 128, 12]; size = [.55, .85, .95, .7, 2.5, 2.0, 1.45, 1.4]
for i, r in enumerate(rx): S(CX-r, CY-r*.33, 2*r, 2*r*.33, line=list(C.values())[i], weight=1.25, alpha=.45, key=f'o{i}')
ball('sun', CX, CY, 4.4, big=True, key='sun', after=('o0', 'o1'))
for i, n in enumerate(N): t = math.radians(ang[i]); ball(n, CX+rx[i]*math.cos(t), CY-rx[i]*.33*math.sin(t), size[i], big=size[i] > 1.3, after=f'o{i}')
stars(30, 5, lambda x, y: ((x-CX)/6)**2 + ((y-CY)/4)**2 > 1 and not (x < 13 and y < 6.3))
T(1.6, .7, 16, 4, '太阳系', 88, W, bold=True, valign='middle'); T(1.7, 4.8, 16, 1.2, '从太阳到海王星', 22, G)
done()

# ---------- 比大小 ----------
d.add(P, 'bg', A+'bg.jpg', pri=9)
k = 6.4/KM['jupiter']; sun = 1392000*k
S(1.9-sun, 9.8-sun/2, sun, sun, fill='FFA02E', glow=('FF6A1A', 45), drop=True, pri=8)
T(3.4, 1.1, 28, 2.2, '按真实比例排在一起', 40, W, bold=True, valign='middle')
for n, x in zip(N, (4.6, 6.4, 8.2, 10.0, 14.3, 23.3, 29.9, 32.3)):
    dia = KM[n]*k; ball(n, x, 9.8, dia, big=dia > 2, pri=5)
    T(x-1.2, 14.6, 2.4, .9, N[n], 15, C[n], bold=True, align='center'); T(x-1.2, 15.4, 2.4, .8, f'{KM[n]:,}', 12, M, align='center')
T(3.4, 17.4, 28, .8, '左边的弧线是同比例的太阳边缘。数字为赤道直径，单位公里。', 13, M)
stars(12, 3, lambda x, y: x > 3 and (4 < y < 5.8 or 17.9 < y)); done()

INFO = [('mercury', '离太阳最近，\n却不是最热的行星。', '88 天', '167 ℃'), ('venus', '厚厚的二氧化碳大气，\n把热量牢牢困住。', '225 天', '464 ℃'),
        ('earth', '目前已知\n唯一有生命的星球。', '365 天', '15 ℃'), ('mars', '红色来自满地的氧化铁，\n也就是铁锈。', '687 天', '−65 ℃'),
        ('jupiter', '太阳系里最大的行星，\n没有能站立的固体表面。', '11.9 年', '−110 ℃'), ('saturn', '光环主要由冰块\n和岩石组成。', '29.4 年', '−140 ℃'),
        ('uranus', '它几乎是躺着\n绕太阳转的。', '83.7 年', '−195 ℃'), ('neptune', '离太阳最远，\n也是风最猛的行星。', '163.7 年', '−200 ℃')]
for i, (n, say, year, temp) in enumerate(INFO):
    c = C[n]; right = i % 2 == 0; X = 1.7 if right else 19.4; hx, hy, hd = (25.2, 9.5, 17.5) if right else (8.2, 9.5, 17.5)
    if n == 'saturn': hx, hd = 8.6, 9.2
    H = f'hero{P}'; R0, R1 = f'r{P}0', f'r{P}1'
    d.add(P, 'bg', A+'bg.jpg', pri=9)
    for j, e in enumerate((1.12, 1.24)):
        q = hd*e if n != 'saturn' else 19*e/1.12*.93
        S(hx-q/2, hy-q/2, q, q, line=c, weight=1, alpha=.55+.2*j, drop=True, dash=4 if j else None, key=f'r{P}{j}', pri=8)
    ball(n, hx, hy, hd, big=True, key=H, after=(f'r{P}0', f'r{P}1'), pri=7)
    T(X, 1.1, 12.6, 2.9, N[n], 60, c, bold=True, valign='middle'); T(X, 4.2, 12.8, 2.3, say, 20, W)
    for j, (v, l) in enumerate(((f'{KM[n]:,}', '直径（公里）'), (year, '公转一圈'), (temp, '平均温度'))):
        T(X+j*4.25, 12.9, 4.2, 1.4, v, 24, W, bold=True, valign='middle'); T(X+j*4.25, 14.3, 4.2, .8, l, 13, M)
    if i < 7:
        nx = INFO[i+1][0]; ball(nx, X+.8, 17, 1.4 if nx != 'saturn' else .9); T(X+2.1, 16.5, 8, 1, '下一站：'+N[nx], 14, C[nx], valign='middle')
    g = 7.4
    if n == 'mercury':
        T(X, g, 12, 1, '昼夜温差超过 600 ℃', 18, c, bold=True); S(X, g+1.5, 12.4, .9, geo=5, fill='3B82F6', fill2='FF6B2C', grad=(2, 1))
        T(X, g+2.7, 6, .9, '夜晚 −180 ℃', 16, '8FB8FF'); T(X+6.4, g+2.7, 6, .9, '白天 430 ℃', 16, 'FF9B6B', align='right')
    elif n == 'venus':
        for j, (l, v) in enumerate((('自转一圈', 243), ('公转一圈', 225))):
            T(X, g+j*2.4, 12, .9, f'{l}  {v} 天', 16, W); S(X, g+1+j*2.4, 12.4*v/243, .8, geo=5, fill=c, fill2='C9731A', grad=(2, 1))
    elif n == 'earth':
        ball('earth', X+1, g+1.6, 1.8, morph=False); ball('moon', X+11.8, g+1.6, .5*1.0)
        for j in range(14): S(X+2.4+j*.64, g+1.52, .16, .16, fill=c, drop=True)
        T(X, g+3.1, 12.6, 1, '月球在 38.4 万公里外，光走 1.3 秒', 16, W)
    elif n == 'mars':
        S(X, g, 8.4, 4.0, geo=7, fill='FF7A4D', fill2='5A1E10'); S(X+8.8, g+4-1.6, 3.4, 1.6, geo=7, fill='B9C4D6', fill2='4A5568')
        T(X, g+4.1, 8.4, .9, '奥林帕斯山 约 22 公里', 14, c, align='center'); T(X+8.2, g+4.1, 4.6, .9, '珠峰 8.8 公里', 14, G, align='center')
    elif n == 'jupiter':
        for j in range(11): ball('earth', hx-hd/2+hd/11.2*(j+.6), hy, hd/11.2*.96, morph=False, after=H)
        T(X, g+.4, 12.4, 3.4, '横着能排下\n11 个地球', 36, W, bold=True)
    elif n == 'saturn':
        S(X, g+1.7, 12.4, 2.7, geo=1, fill='3BA7FF', fill2='0B2A5C', alpha=.25, key='water'); ball('saturn', X+6.2, g+2.05, 1.9, morph=False, after='water')
        T(X, g-.1, 12.4, 1, '密度只有水的 0.69 倍', 18, c, bold=True)
    elif n == 'uranus':
        for j, (m, t, l) in enumerate((('earth', 23.4, '地球 23.4°'), ('uranus', 97.8, '天王星 97.8°'))):
            q = X+2.8+j*6.6; S(q-.03, g-.2, .06, 4.2, geo=1, fill=W, rot=t, drop=True, key=f'ax{j}'); ball(m, q, g+1.9, 2.4, morph=False, after=f'ax{j}'); T(q-2.8, g+4.1, 5.6, .9, l, 16, C[m], align='center')
    else:
        for j, (a, l) in enumerate(((0, 9), (2.4, 10), (.8, 7.6), (3.4, 9), (1.4, 10.4))): S(X+a, g+.2+j*.55, l, .16, geo=5, fill='FFFFFF', fill2='1D3FA8', grad=(2, 1))
        T(X, g+3.3, 12.6, 1.2, '风速超过 2,000 公里/小时', 20, c, bold=True)
    stars(12, 3, lambda x, y: math.hypot(x-hx, y-hy) > (hd/2+.6 if n != 'saturn' else 10.5) and not (X-.4 < x < X+12.9 and .8 < y < 18.2)); done()
d.add(P, 'bg', A+'bg.jpg', pri=9); T(1.7, 1.1, 30, 2.2, '太阳光要走多久', 40, W, bold=True, valign='middle')
for i, (n, m, l) in enumerate(zip(N, (3.2, 6.0, 8.3, 12.7, 43.3, 79.6, 159.5, 251), ('3.2 分钟', '6.0 分钟', '8.3 分钟', '12.7 分钟', '43.3 分钟', '1.3 小时', '2.7 小时', '4.2 小时'))):
    y = 4.2+i*1.66; T(1.7, y, 3, 1.2, N[n], 18, C[n], bold=True, valign='middle'); w = 21.5*m/251
    S(5, y+.3, w, .6, geo=5, fill=C[n], fill2='FFFFFF', grad=(2, 1), key=f'b{i}'); ball(n, 5+w+.9, y+.6, 1.15 if n != 'saturn' else .75, after=f'b{i}'); T(5+w+1.9, y, 4.6, 1.2, l, 18, W, valign='middle')
done()
d.add(P, 'bg', A+'bg.jpg', pri=9); stars(26, 4, lambda x, y: math.hypot(x-22, y-8.5) > 3)
ball('earth', 22, 8.5, .42); S(20.6, 7.1, 2.8, 2.8, line=C['earth'], weight=1.5); d.add(P, 'arrow', 14.8, 8.5, 20.3, 8.5, C['earth'])
T(1.7, 6.9, 13, 3.2, '我们在这里', 54, W, bold=True, valign='middle')
T(1.7, 16.9, 30, 1.3, '行星贴图：Solar System Scope（CC BY 4.0），基于 NASA 影像。行星数据：NASA 行星资料表。', 13, M)
done(last=True)

# ---------- 全屏放映 ----------
for i in range(1, 13):
    t = d.pres.Slides[i].SlideShowTransition; t.EntryEffect = 3844 if i == 1 else 3954; t.Duration = 2; t.AdvanceOnTime = -1; t.AdvanceTime = 2.6
d.app.ActiveWindow.ViewType = 9; d.app.ActiveWindow.View.GotoSlide(1); d.save(out)
if '--截图' in sys.argv: d.shots(sys.argv[sys.argv.index('--截图')+1])
if show: print('放映开始', flush=True); s = d.pres.SlideShowSettings; s.AdvanceMode = 2; s.Run(); d.focus_last()
print('完成')
