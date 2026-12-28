"""多鼠标协作：最多 20 个鼠标共用一个任务池，同时在所有页面上做，谁空了谁领下一件。
内容由 WPS 接口写入；鼠标是画出来的，跟着各自正在做的元素走，不占用真正的鼠标。"""
import colorsys, os, tempfile, time
from collections import Counter
from PIL import Image
from Xlib import X
from .deck import Deck, CM, SHAPES, rgb, ok
from .cursors import Screen, Cursor

def ease(t): return t*t*(3-2*t)
def val(v): return v[1] if isinstance(v, tuple) else v

def gradient(a, b, horizontal):
    d = os.path.join(tempfile.gettempdir(), 'wps-live'); os.makedirs(d, exist_ok=True); f = f'{d}/{a}-{b}-{int(horizontal)}.png'
    if not os.path.exists(f):
        m = Image.linear_gradient('L')
        if horizontal: m = m.rotate(90)
        Image.composite(Image.new('RGB', m.size, '#'+b), Image.new('RGB', m.size, '#'+a), m).resize((600, 600), Image.LANCZOS).save(f)
    return f

class Page:
    def __init__(self, slide): self.s = slide; self.x0 = self.y0 = 0; self.k = 1
    def px(self, x, y): return self.x0 + x*CM*self.k, self.y0 + y*CM*self.k

class Swarm(Deck):
    def __init__(self, pages=1, workers=20, fps=40, overview=True, label='{}号', **k):
        super().__init__(delay=0, **k)
        self.fps, self.max, self.label = fps, min(workers, 20), label
        self.scr = Screen(); pid = ok(self.rpc.getProcessPid(), '进程号'); self.win = None
        self.pages = []
        for _ in range(pages): self.slide(); self.pages.append(Page(self.s))
        self.app.ActiveWindow.ViewType = 7 if overview else 9          # 多页浏览视图：所有页同时可见
        for _ in range(80):
            self.win = self.scr.raise_pid(pid)
            if self.win: break
            time.sleep(.1)
        if not self.win: raise RuntimeError('没找到 WPS 窗口')
        time.sleep(1.2); self.cs = []; self.single = not overview
        if overview: self.locate()
        else: self.stage(1)
        self.queue, self.done = [], set(); self.over = [(p.x0, p.y0, p.k) for p in self.pages]
    def stage(self, n):
        """切到单页大画布，在第 n 页上做"""
        self.app.ActiveWindow.ViewType = 9; self.app.ActiveWindow.View.GotoSlide(n); time.sleep(1)
        p = self.pages[n-1]; p.x0, p.y0, p.k = max(self.find(), key=lambda f: f[2])
    def follow(self):
        """单页模式：图形伸出页面时 WPS 会挪动画布，鼠标要跟着校准"""
        w = self.app.ActiveWindow; x0, y0, x1 = (val(v) for v in (w.PointsToScreenPixelsX(0), w.PointsToScreenPixelsY(0), w.PointsToScreenPixelsX(960)))
        if x1 - x0 > 200: p = self.pages[-1]; p.x0, p.y0, p.k = x0, y0, (x1-x0)/960
    def focus_last(self):
        """让放映窗口拿到焦点，免得系统弹“已就绪”的通知"""
        pid = ok(self.rpc.getProcessPid(), '进程号')
        for _ in range(8): self.scr.raise_pid(pid, last=True); time.sleep(.15)
    def new_page(self):
        """单页模式：新建一页并翻过去，画布位置和上一页相同"""
        old = self.pages[-1]; self.slide(); p = Page(self.s); p.x0, p.y0, p.k = old.x0, old.y0, old.k
        self.pages.append(p); time.sleep(.4)
    def overview(self):
        """切回多页视图，所有页同时可见"""
        self.app.ActiveWindow.ViewType = 7; time.sleep(.8)
        for p, m in zip(self.pages, self.over): p.x0, p.y0, p.k = m
    def locate(self):
        found = self.find()
        if len(found) < len(self.pages): raise RuntimeError(f'只找到 {len(found)} 页，需要 {len(self.pages)} 页')
        for p, m in zip(self.pages, found): p.x0, p.y0, p.k = m
    def find(self):
        """从 WPS 窗口画面里找出每一页的位置"""
        w = self.win; g = w.get_geometry(); o = w.translate_coords(self.scr.root, 0, 0); ox, oy = -o.x, -o.y
        band, rows = 256, []
        for y in range(0, g.height, band):
            h = min(band, g.height - y); r = w.get_image(0, y, g.width, h, X.ZPixmap, 0xffffffff)
            rows.append(Image.frombytes('RGB', (g.width, h), r.data, 'raw', 'BGRX'))
        im = Image.new('RGB', (g.width, g.height)); y = 0
        for r in rows: im.paste(r, (0, y)); y += r.height
        bg = tuple(int(self.bg[i:i+2], 16) for i in (0, 2, 4)); px = im.load(); found = []
        near = lambda c: all(abs(a-b) <= 2 for a, b in zip(c, bg))
        for y in range(0, g.height, 6):
            x = 0
            while x < g.width:
                if near(px[x, y]) and not any(a <= x < a+w_ and b <= y < b+h_ for a, b, w_, h_ in found):
                    e = x
                    while e < g.width and near(px[e, y]): e += 1
                    if e - x > 200:
                        a, t, b = x, y, y
                        while t > 0 and near(px[a+20, t-1]): t -= 1
                        while b < g.height-1 and near(px[a+20, b+1]): b += 1
                        while a > 0 and near(px[a-1, (t+b)//2]): a -= 1
                        if abs((e-a)/(b-t+1) - 16/9) < .05: found.append((a, t, e-a, b-t+1))
                    x = e
                x += 12
        return [(x+ox, y+oy, w_/960) for x, y, w_, h_ in found]
    # ---- 动作：生成器，每 yield 一次交还控制 ----
    def glide(self, c, p, x, y):
        x1, y1 = p.px(x, y); x0, y0 = c.x, c.y; n = max(8, min(26, int(((x1-x0)**2+(y1-y0)**2)**.5/55)))
        for i in range(1, n+1): t = ease(i/n); c.move(x0+(x1-x0)*t, y0+(y1-y0)*t); yield 0
    def grow(self, c, p, sh, x, y, w, h, n=6):
        for i in range(1, n+1):
            t = ease(i/n); sh.Width = max(2, w*CM*t); sh.Height = max(2, h*CM*t); c.move(*p.px(x+w*t, y+h*t)); yield 1
    def typing(self, tr, text, step=3):
        text = text.replace('\n', '\r')
        for i in range(step, len(text)+step, step): tr.Text = text[:i]; yield 1
    def do_box(self, c, p, x, y, w, h, text='', size=18, color='FFFFFF', fill=None, bold=False, align='left', valign='top', shape='rect'):
        yield from self.glide(c, p, x, y)
        sh = ok(p.s.Shapes.AddShape(SHAPES[shape], x*CM, y*CM, 2, 2), '加形状'); sh.Shadow.Visible = 0
        if fill: sh.Line.Visible = 0; sh.Fill.Solid(); sh.Fill.ForeColor.RGB = rgb(fill)
        else: sh.Fill.Visible = 0; sh.Line.Visible = -1; sh.Line.Weight = 1.5; sh.Line.ForeColor.RGB = rgb(color)
        yield 1
        yield from self.grow(c, p, sh, x, y, w, h)
        if text:
            self._text(sh.TextFrame, text[:1], size, color, bold, align, valign, 1.0); yield 1
            yield from self.typing(sh.TextFrame.TextRange, text)
        sh.Line.Visible = 0; yield 1
    def do_pic(self, c, p, path, x, y, w, h, alt='', border=None, name=None):
        yield from self.glide(c, p, min(33, max(.5, x)), min(18.5, max(.5, y)))
        sh = ok(p.s.Shapes.AddPicture(path, 0, -1, x*CM, y*CM, w*CM, h*CM), '加图片'); sh.LockAspectRatio = 0; sh.AlternativeText = alt
        if name: sh.Name = name
        if border: sh.Line.Visible = -1; sh.Line.ForeColor.RGB = rgb(border); sh.Line.Weight = 2.5
        yield 1
        yield from self.grow(c, p, sh, x, y, w, h, 8); sh.LockAspectRatio = -1; yield 1
    def do_bg(self, c, p, path):
        yield from self.glide(c, p, 17, 9.5); p.s.Background.Fill.UserPicture(path); yield 1
    def do_shape(self, c, p, x, y, w, h, geo=9, fill=None, fill2=None, grad=(1, 1), line=None, weight=1, alpha=0, rot=0, drop=False, name=None, dash=None, glow=None):
        yield from self.glide(c, p, min(33, max(1, x + (w/2 if drop else 0))), min(18, max(1, y + (h/2 if drop else 0))))
        sh = ok(p.s.Shapes.AddShape(geo, x*CM, y*CM, w*CM if drop else 2, h*CM if drop else 2), '加形状')
        if fill:
            sh.Fill.ForeColor.RGB = rgb(fill)
            if fill2: sh.Fill.UserPicture(gradient(fill, fill2, grad[0] == 2))     # Linux 版 WPS 的渐变接口无效，用渐变图代替
            if alpha: sh.Fill.Transparency = alpha
        else: sh.Fill.Visible = 0
        if line:
            sh.Line.ForeColor.RGB = rgb(line); sh.Line.Weight = weight
            if alpha and not fill: sh.Line.Transparency = alpha
            if dash: sh.Line.DashStyle = dash
        else: sh.Line.Visible = 0
        if rot: sh.Rotation = rot
        if glow: sh.Glow.Radius = glow[1]; sh.Glow.Color.RGB = rgb(glow[0]); sh.Glow.Transparency = .45
        if name: sh.Name = name
        yield 1
        if not drop: yield from self.grow(c, p, sh, x, y, w, h, 6)
    def do_stars(self, c, p, pts):
        for x, y, d, col in pts:
            x1, y1 = p.px(x, y); x0, y0 = c.x, c.y
            for i in (1, 2, 3): c.move(x0+(x1-x0)*i/3, y0+(y1-y0)*i/3); yield 0
            sh = ok(p.s.Shapes.AddShape(9, x*CM, y*CM, d*CM, d*CM), '加星星'); sh.Line.Visible = 0; sh.Fill.ForeColor.RGB = rgb(col); yield 1
    def do_arrow(self, c, p, x1, y1, x2, y2, color):
        yield from self.glide(c, p, x1, y1)
        sh = ok(p.s.Shapes.AddLine(x1*CM, y1*CM, x2*CM, y2*CM), '加箭头'); sh.Line.ForeColor.RGB = rgb(color); sh.Line.Weight = 3; sh.Line.EndArrowheadStyle = 2; yield 1
        yield from self.glide(c, p, x2, y2)
    def do_table(self, c, p, rows, x, y, widths, rowh, style):
        """先画出空表，再把每一格放回任务池，大家分着填"""
        yield from self.glide(c, p, x, y)
        sh = ok(p.s.Shapes.AddTable(len(rows), len(widths), x*CM, y*CM, sum(widths)*CM, rowh*len(rows)*CM), '加表格'); t = sh.Table
        for j, w in enumerate(widths, 1): t.Columns[j].Width = w*CM
        for i, row in enumerate(rows, 1):
            for j, text in enumerate(row, 1):
                q = val(t.Cell(i, j)); st = style(i, j); q.Shape.Fill.Solid(); q.Shape.Fill.ForeColor.RGB = rgb(st['fill'])
                self.add(p, 'cell', q, text, st, x+sum(widths[:j-1])+.8, y+rowh*(i-.5))
                yield 1
            t.Rows[i].Height = rowh*CM; yield 1
    def do_cell(self, c, p, q, text, st, x, y):
        yield from self.glide(c, p, x, y)
        tf = q.Shape.TextFrame; self._text(tf, text[:1], 18, st['color'], st['bold'], 'left', 'middle', 1.0, cell=True); tf.MarginLeft = 8; yield 1
        yield from self.typing(tf.TextRange, text)
    def do_notes(self, c, p, text):
        yield from self.glide(c, p, 30, 18); p.s.NotesPage.Shapes.Placeholders[2].TextFrame.TextRange.Text = text; yield 1
    # ---- 任务池 ----
    COST = dict(bg=95, table=99, stars=40, shape=35, pic=50, box=30, arrow=20, cell=15, notes=1)
    def add(self, page, kind, *a, key=None, after=None, pri=0, **k):
        self.queue.append(dict(page=page if isinstance(page, Page) else self.pages[page-1], kind=kind, a=a, k=k, key=key, after=after, pri=pri))
    def take(self, c):
        """领一件能做的：先做费时的，同样费时就挑离自己最近的"""
        ready = [j for j in self.queue if not j['after'] or set([j['after']] if isinstance(j['after'], str) else j['after']) <= self.done]
        if not ready: return None
        def rank(j):
            a = j['a']
            if j['kind'] == 'cell': pos = a[-2:]
            else: pos = next((a[i:i+2] for i in range(len(a)-1) if all(isinstance(v, (int, float)) for v in a[i:i+2])), (30, 18))
            x, y = j['page'].px(*pos); return -j['pri'], -self.COST[j['kind']], (x-c.x)**2+(y-c.y)**2
        j = min(ready, key=rank); self.queue.remove(j); return j
    def run(self, keep=False):
        """做完任务池里的活。keep=True 时鼠标留在画面上，接着做下一页"""
        n = min(self.max, len(self.queue)); t0 = time.time(); live = {}; g = self.scr.root.get_geometry()
        while len(self.cs) < n:
            i = len(self.cs); col = '#%02x%02x%02x' % tuple(int(v*255) for v in colorsys.hls_to_rgb((i*.381966) % 1, .42, .75))
            c = Cursor(self.scr, self.label.format(i+1), col); c.move(g.width*(.08+.88*i/self.max), g.height*.8); self.cs.append(c)
        cs = self.cs; n = len(cs)
        count, busy, frames, rot = Counter(), Counter(), 0, 0
        def begin(c):
            j = self.take(c)
            if j: live[c] = (getattr(self, 'do_'+j['kind'])(c, j['page'], *j['a'], **j['k']), j); count[c] += 1
        for c in cs: begin(c)
        while live or self.queue:
            t = time.time(); frames += 1
            if self.single and frames % 4 == 0: self.follow()
            order = list(live); rot += 1; order = order[rot % len(order):] + order[:rot % len(order)] if order else []
            for c in order:
                busy[c] += 1
                if time.time()-t > .026: continue     # 每帧限时，保证鼠标移动流畅
                gen, j = live[c]
                try: next(gen)
                except StopIteration:
                    if j['key']: self.done.add(j['key'])
                    del live[c]; begin(c)
            for c in cs:
                if c not in live and self.queue: begin(c)
                elif c not in live and not keep and c.x > -W0: c.move(-W0*2, -W0*2)       # 没活了就退场
            self.scr.flush(); time.sleep(max(0, 1/self.fps - (time.time()-t)))
        sec = time.time()-t0
        print(f'{n} 个鼠标，{sum(count.values())} 件任务，{sec:.1f} 秒，每秒 {frames/sec:.0f} 帧')
        print('每个鼠标做的件数', [count[c] for c in cs]); print('平均忙碌', f'{sum(busy.values())/frames/n:.0%}', flush=True)
        if not keep:
            for c in cs: c.close()
            self.cs = []
        self.scr.flush()
W0 = 400
