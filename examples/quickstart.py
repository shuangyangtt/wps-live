"""最小例子：两页。用法：wps-live run quickstart.py 输出.pptx"""
import sys
from wpslive import Studio

s = Studio(cursors=8, background='0B1020')
s.text(2, 2, 26, 3, '你好，WPS', size=60, bold=True)
s.text(2, 5.4, 26, 1.5, '这一页由 8 个鼠标一起完成', size=22, color='9FB3D9')
for i, c in enumerate(('5AA9FF', '8FE3E8', 'F2C46D', 'FF7A4D')):
    s.shape(2+i*7.6, 9, 6.8, 5, 'round', fill=c, fill2='1B2440', key=f'card{i}', name=f'!!card{i}')
    s.text(2.6+i*7.6, 9.6, 5.6, 1.6, f'第 {i+1} 块', size=24, bold=True, after=f'card{i}')
s.next_page()

s.text(2, 2, 26, 3, '同名的形状会平滑变形', size=44, bold=True)
for i, c in enumerate(('5AA9FF', '8FE3E8', 'F2C46D', 'FF7A4D')):
    s.shape(2, 6+i*2.8, 8+i*7, 2, 'round', fill=c, fill2='1B2440', grad=(2, 1), name=f'!!card{i}')
s.finish(sys.argv[1] if len(sys.argv) > 1 else 'quickstart.pptx', play='--no-play' not in sys.argv, seconds=2)
