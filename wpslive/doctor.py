"""检查这台电脑能不能用。"""
import os, platform, shutil, sys

def main():
    bad = 0
    def show(good, name, tip=''):
        nonlocal bad; bad += not good; print('✓' if good else '✗', name, '' if good else '—— ' + tip)
    show(platform.machine() == 'x86_64', '处理器是 x86_64', 'pywpsrpc 只提供 x86_64 安装包')
    show(shutil.which('wpp'), '已安装 WPS 演示', '请先从 https://www.wps.cn/product/wpslinux 安装 WPS Office')
    try: import pywpsrpc.rpcwppapi; show(True, 'WPS 接口可以加载')
    except ImportError as e: show(False, 'WPS 接口可以加载', str(e))
    conf = os.path.expanduser('~/.config/Kingsoft/Office.conf'); text = open(conf, errors='replace').read() if os.path.exists(conf) else ''
    show('AppComponentMode=prome_independ' in text, 'wps-live 专用配置是多组件模式', '请重新运行 install.sh')
    show('AcceptedEULA=true' in text, '已同意 WPS 许可协议', '运行 wps-live setup，在打开的 WPS 窗口里自己阅读并确认')
    try:
        from Xlib import display
        d = display.Display(); show(any(a.depth == 32 for a in d.screen().allowed_depths), '桌面支持透明窗口', '请开启桌面的合成效果'); d.close()
    except Exception as e: show(False, '能连上 X11 / XWayland', str(e) or type(e).__name__)
    return 1 if bad else 0

if __name__ == '__main__': sys.exit(main())
