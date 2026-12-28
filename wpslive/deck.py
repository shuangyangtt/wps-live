"""在 Linux 上实时操作 WPS 演示窗口（经 pywpsrpc，接口同 Windows 的 COM/VBA）。单位：厘米。"""
import os, sys, time
from pywpsrpc.rpcwppapi import createWppRpcInstance
from pywpsrpc.common import QtApp

CM = 28.3465
SHAPES = {'rect': 1, 'round': 5, 'triangle': 7, 'ellipse': 9}
ALIGN = {'left': 1, 'center': 2, 'right': 3}
ANCHOR = {'top': 1, 'middle': 3, 'bottom': 4}

def rgb(h): return int(h[4:6] + h[2:4] + h[0:2], 16)

def ok(r, what):
    hr, v = r if isinstance(r, tuple) else (r, None)
    if hr: raise RuntimeError(f'{what} 失败：{hr & 0xffffffff:#x}')
    return v

class Deck:
    def __init__(self, font='Noto Sans CJK SC', bg='FFFFFF', delay=.35):
        self.q = QtApp(sys.argv); self.font, self.bg, self.delay = font, bg, delay
        self.rpc = ok(createWppRpcInstance(), '创建接口')
        self.app = ok(self.rpc.getWppApplication(), '启动 WPS')
        if os.environ.get('WPS_LIVE_USER_HOME'): os.environ['HOME'] = os.environ['WPS_LIVE_USER_HOME']    # WPS 已启动，脚本里的 ~ 恢复成用户自己的目录
        self.pres = ok(self.app.Presentations.Add(-1), '新建文稿')
        self.pres.PageSetup.SlideWidth, self.pres.PageSetup.SlideHeight = 960, 540
        self.s = None
    def tick(self): time.sleep(self.delay)
    def slide(self):
        n = self.pres.Slides.Count + 1
        self.s = ok(self.pres.Slides.Add(n, 12), '加页')
        self.s.FollowMasterBackground = 0
        f = self.s.Background.Fill; f.Solid(); f.ForeColor.RGB = rgb(self.bg)
        try: self.app.ActiveWindow.View.GotoSlide(n)
        except Exception as e: print('翻页', e)
        self.tick()
    def _text(self, tf, text, size, color, bold, align, valign, spacing, cell=False):
        tf.WordWrap = -1
        if not cell: tf.AutoSize = 0
        tf.MarginLeft = tf.MarginRight = tf.MarginTop = tf.MarginBottom = 0
        tf.VerticalAnchor = ANCHOR[valign]
        r = tf.TextRange; r.Text = text.replace('\n', '\r')
        r.Font.Name = self.font; r.Font.NameFarEast = self.font
        r.Font.Size = size; r.Font.Bold = -1 if bold else 0; r.Font.Color.RGB = rgb(color)
        r.ParagraphFormat.Alignment = ALIGN[align]; r.ParagraphFormat.SpaceWithin = spacing
    def box(self, x, y, w, h, text='', size=18, color='FFFFFF', fill=None, bold=False, align='left', valign='top', shape='rect', spacing=1.0, radius=None):
        sh = ok(self.s.Shapes.AddShape(SHAPES[shape], x*CM, y*CM, w*CM, h*CM), '加形状')
        sh.Line.Visible = 0; sh.Shadow.Visible = 0
        if fill: sh.Fill.Solid(); sh.Fill.ForeColor.RGB = rgb(fill)
        else: sh.Fill.Visible = 0
        if text: self._text(sh.TextFrame, text, size, color, bold, align, valign, spacing)
        self.tick(); return sh
    def pic(self, path, x, y, w, h, alt='', border=None):
        sh = ok(self.s.Shapes.AddPicture(path, 0, -1, x*CM, y*CM, w*CM, h*CM), '加图片')
        if border: sh.Line.Visible = -1; sh.Line.ForeColor.RGB = rgb(border); sh.Line.Weight = 2.5
        sh.AlternativeText = alt; self.tick(); return sh
    def arrow(self, x1, y1, x2, y2, color, weight=3):
        sh = ok(self.s.Shapes.AddLine(x1*CM, y1*CM, x2*CM, y2*CM), '加箭头')
        sh.Line.ForeColor.RGB = rgb(color); sh.Line.Weight = weight; sh.Line.EndArrowheadStyle = 2
        self.tick(); return sh
    def table(self, rows, x, y, widths, rowh, style):
        sh = ok(self.s.Shapes.AddTable(len(rows), len(rows[0]), x*CM, y*CM, sum(widths)*CM, rowh*len(rows)*CM), '加表格')
        t = sh.Table
        for j, w in enumerate(widths, 1): t.Columns[j].Width = w*CM
        for i, row in enumerate(rows, 1):
            for j, text in enumerate(row, 1):
                c = t.Cell(i, j); c = c[1] if isinstance(c, tuple) else c
                st = style(i, j); f = c.Shape.Fill; f.Solid(); f.ForeColor.RGB = rgb(st['fill'])
                self._text(c.Shape.TextFrame, text, 18, st['color'], st['bold'], 'left', 'middle', 1.0, cell=True)
                c.Shape.TextFrame.MarginLeft = 8
            t.Rows[i].Height = rowh*CM; self.tick()
        return sh
    def notes(self, text):
        self.s.NotesPage.Shapes.Placeholders[2].TextFrame.TextRange.Text = text
    def save(self, path):
        ok(self.pres.SaveAs(os.path.abspath(path)), '保存')
    def shots(self, folder, width=1280):
        """把每页导出成图片，用来检查排版"""
        os.makedirs(folder, exist_ok=True)
        for i in range(1, self.pres.Slides.Count + 1):
            s = self.pres.Slides[i]
            ok(s.Export(f'{folder}/{i}.png', 'PNG', width, width*9//16), '导出')
