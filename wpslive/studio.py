"""给使用者的简单接口：按页描述要放什么，鼠标们自己分工做完。单位：厘米，一页是 33.87 × 19.05。"""
import os
from .deck import SHAPES
from .swarm import Swarm

TRANSITIONS = {'morph': 3954, 'fade': 3844, 'vortex': 3861, 'honeycomb': 3896}

class Studio:
    """
    s = Studio(cursors=20, background='0B1020')
    s.text(2, 2, 20, 3, '标题', size=60, bold=True)
    s.next_page()
    s.finish('out.pptx')
    """
    def __init__(self, cursors=20, background='FFFFFF', font='Noto Sans CJK SC', label='{}号'):
        self.swarm = Swarm(1, cursors, overview=False, bg=background, font=font, label=label)
        self.page = 1
    def _add(self, kind, *a, **k): self.swarm.add(self.page, kind, *a, **k)
    # 所有方法都可以加：key='名字'（给这件活起名）、after='名字'（等那件做完再做）、pri=数字（越大越先做）
    def text(self, x, y, w, h, text, size=18, color='FFFFFF', **k):
        """文字框。可选 bold、align=left/center/right、valign=top/middle/bottom、fill=底色、shape=rect/round/ellipse"""
        self._add('box', x, y, w, h, text, size, color, **k)
    def shape(self, x, y, w, h, kind='rect', **k):
        """形状。可选 fill、fill2（渐变的另一头）、grad=(1,1) 竖向 / (2,1) 横向、line、weight、alpha、rot、glow=(颜色, 大小)、name"""
        self._add('shape', x, y, w, h, geo=SHAPES.get(kind, kind), **k)
    def image(self, path, x, y, w, h, alt='', **k):
        """图片。name='!!名字' 在相邻两页相同时，放映会平滑变形"""
        self._add('pic', os.path.abspath(path), x, y, w, h, alt, **k)
    def arrow(self, x1, y1, x2, y2, color='FFFFFF', **k): self._add('arrow', x1, y1, x2, y2, color, **k)
    def dots(self, points, **k):
        """一串小圆点：[(x, y, 直径, 颜色), …]，由同一个鼠标点完"""
        self._add('stars', points, **k)
    def table(self, rows, x, y, widths, row_height, style, **k):
        """表格，每一格由不同的鼠标填。style(行, 列) 返回 dict(fill=, color=, bold=)，行列从 1 开始"""
        self._add('table', rows, x, y, widths, row_height, style, **k)
    def background(self, path): self._add('bg', os.path.abspath(path), pri=99)
    def notes(self, text): self._add('notes', text)
    def next_page(self):
        """把这一页做完，再新建下一页"""
        self.swarm.run(keep=True); self.swarm.new_page(); self.page += 1
    def finish(self, path, play=True, transition='morph', seconds=2.6, shots=None):
        """做完最后一页，保存；play=True 时接着全屏放映，每页停留 seconds 秒；shots=文件夹 时把每页导出成图片"""
        self.swarm.run(); d = self.swarm
        for i in range(1, self.page+1):
            t = d.pres.Slides[i].SlideShowTransition
            t.EntryEffect = TRANSITIONS['fade' if i == 1 else transition]; t.Duration = 2; t.AdvanceOnTime = -1; t.AdvanceTime = seconds
        d.app.ActiveWindow.View.GotoSlide(1); d.save(path)
        if shots: d.shots(os.path.abspath(shots))
        if play: s = d.pres.SlideShowSettings; s.AdvanceMode = 2; s.Run(); d.focus_last()
    def close(self): self.swarm.pres.Saved = -1; self.swarm.app.Quit()
