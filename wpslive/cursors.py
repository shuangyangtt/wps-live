"""画在 WPS 窗口上方的多个带名字的鼠标。只是显示用：不接收点击，也不占用真正的鼠标。"""
from Xlib import X, display, Xatom
from Xlib.ext import shape
from Xlib.protocol import event
from PIL import Image, ImageDraw, ImageFont
import glob, subprocess

FONT = subprocess.run(['fc-match', '-f', '%{file}|%{index}', 'Noto Sans CJK SC:bold'], capture_output=True, text=True).stdout.split('|')
W, H = 200, 84

class Screen:
    def __init__(self):
        self.d = display.Display(); self.s = self.d.screen(); self.root = self.s.root
        self.vis = next(v.visual_id for a in self.s.allowed_depths if a.depth == 32 for v in a.visuals)
        self.cmap = self.root.create_colormap(self.vis, X.AllocNone)
    def raise_pid(self, pid, last=False):
        """把某个进程的主窗口放到最前面"""
        ids = self.root.get_full_property(self.d.intern_atom('_NET_CLIENT_LIST'), X.AnyPropertyType).value
        for i in (reversed(ids) if last else ids):
            w = self.d.create_resource_object('window', i)
            p = w.get_full_property(self.d.intern_atom('_NET_WM_PID'), X.AnyPropertyType)
            if p and self.related(p.value[0], pid):
                e = event.ClientMessage(window=w, client_type=self.d.intern_atom('_NET_ACTIVE_WINDOW'), data=(32, [2, X.CurrentTime, 0, 0, 0]))
                self.root.send_event(e, event_mask=X.SubstructureRedirectMask | X.SubstructureNotifyMask); self.d.sync()
                return w
    @staticmethod
    def related(pid, top):
        """接口给的可能是启动脚本的进程号，窗口属于它的子进程"""
        while pid > 1:
            if pid == top: return True
            try: pid = int(open(f'/proc/{pid}/stat').read().rsplit(')', 1)[1].split()[1])
            except OSError: return False
        return False
    def flush(self): self.d.flush()

class Cursor:
    def __init__(self, scr, name, color):
        self.scr, self.x, self.y = scr, 0, 0
        im = Image.new('RGBA', (W*2, H*2)); g = ImageDraw.Draw(im)
        g.polygon([(6,6),(6,84),(28,64),(44,98),(60,90),(44,58),(74,58)], fill=color, outline='white', width=5)
        f = ImageFont.truetype(FONT[0], 40, index=int(FONT[1] or 0)); tw = g.textlength(name, font=f)
        g.rounded_rectangle([70, 96, 70+tw+44, 160], 32, fill=color, outline='white', width=4)
        g.text((92, 128), name, font=f, fill='white', anchor='lm')
        im = im.crop((0, 0, W*2, H*2)).resize((W, H), Image.LANCZOS)
        px = bytearray()
        for r, gg, b, a in im.getdata(): px += bytes((b*a//255, gg*a//255, r*a//255, a))
        self.w = scr.root.create_window(-W, -H, W, H, 0, 32, X.InputOutput, scr.vis, background_pixel=0, border_pixel=0, colormap=scr.cmap, override_redirect=1)
        self.w.shape_rectangles(shape.SO.Set, shape.SK.Input, 0, 0, 0, [])
        self.pm = self.w.create_pixmap(W, H, 32); gc = self.pm.create_gc()
        self.pm.put_image(gc, 0, 0, W, H, X.ZPixmap, 32, 0, bytes(px))
        self.w.change_attributes(background_pixmap=self.pm); self.w.map()
    def move(self, x, y):
        self.x, self.y = x, y; self.w.configure(x=int(x)-3, y=int(y)-3, stack_mode=X.Above)
    def close(self): self.w.destroy()
