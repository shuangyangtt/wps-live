# wps-live

**在 Linux 上，看着最多 20 个鼠标在真正的 WPS 演示窗口里，一页一页把 PPT 做出来。**

![制作过程](docs/making.gif)

*A Linux tool that drives a real WPS Presentation window: up to 20 on-screen cursors share one task pool and build the slides live, page by page, then play the slideshow.*

> 本项目受 [yb2460/harness-anything](https://github.com/yb2460/harness-anything) 启发，基于 [timxx/pywpsrpc](https://github.com/timxx/pywpsrpc) 实现。详见[来源与致谢](#来源与致谢)。

## 它能做什么

- **制作时不消耗 token**：鼠标移动、打字、放图、显示、转场和放映全部由本地电脑完成
- **看得见的制作过程**：画图形、放图片、打字、填表格，都直接发生在 WPS 窗口里
- **鼠标不闲着**：所有鼠标共用一个任务池，谁做完谁领下一件，每个都有编号和颜色
- **做完自动放映**：带平滑变形转场，适合录视频
- **得到普通的 PPT 文件**：文字、图形、表格都能继续编辑
- **不影响你平时用的 WPS**：运行时用一份单独的配置，不改你自己的设置

![放映](docs/show.jpg)

## 为什么省 token

常见的 AI 操作电脑，是每一步都截图发给模型，等它判断下一步点哪里，再截图确认。步骤越多，消耗的 token 越多。

wps-live 把“想”和“做”分开：

| 环节 | AI 逐步操作 | wps-live |
|---|---|---|
| 内容和排版 | 模型 | 自己写脚本，或让 AI 写一次 |
| 行星贴图渲染 | — | 本地 |
| 鼠标移动、打字、放图 | 每一步都要问模型 | 本地 |
| WPS 显示、转场、放映 | 本地 | 本地 |
| 同一份再做一遍 | 重新消耗 | 0 token |

脚本写好以后，运行时不调用任何 AI 模型，也不需要 API 密钥，做多少遍都不花 token。如果让 AI 帮忙写脚本或修改内容，那一步仍然会消耗。

### 粗略估算

以自带的 12 页《太阳系》为例，做一遍大约能省 **95% 以上**的 token，之后每重做一遍都是 0。**这是推算，不是实测。**

这份 PPT 有 254 个文字框、图形和图片等元素，另有 578 颗星星。

| | 逐步截图操作 | wps-live |
|---|---|---|
| 不画星星 | 约 1,500 步，约 250 万 token | — |
| 连星星一起画 | 约 2,700 步，约 450 万 token | — |
| 让 AI 写脚本并反复看图修改 | — | 几万到十几万 token |
| 运行一遍 | 同上，每遍都要 | 0 |

估算的假设：

- 每个元素 6 步（插入、拖动、调大小、改颜色、打字、确认），每颗星星 2 步
- 每步新增约 1,700 token：一张截图约 1,500，加上模型的回答
- 没有计入每步重读历史对话的消耗，算上会更多，不过这部分大多能走缓存，单价较低
- 没有计入开发 wps-live 本身的消耗

对比的是“逐步截图、逐步点击”的方式。如果 AI 直接写代码生成 PPT 文件，消耗本来就不高，省不了这么多。实际数字会随模型、截图大小和内容变化。

## 安装

需要：

- x86_64 的 Linux，X11 或带 XWayland 的 Wayland 桌面
- [WPS Office Linux 版](https://www.wps.cn/product/wpslinux)
- Python 3.10 – 3.14（WPS 接口库还不支持更新的版本；安装脚本会自己找合适的）
- 中文字体 Noto Sans CJK SC（没有的话可以在脚本里换别的字体）

```bash
git clone https://github.com/shuangyangtt/wps-live.git
cd wps-live
./install.sh
```

不需要管理员权限，全部装在 `~/.local/share/wps-live`。如果检查结果提示还没同意 WPS 许可协议，运行一次 `wps-live setup`，在打开的窗口里自己阅读并确认。

卸载：`./install.sh --uninstall`

## 使用

```bash
wps-live demo 8          # 倒计时 8 秒后做出 12 页的《太阳系》，然后全屏放映
wps-live run 脚本.py     # 运行自己的脚本
wps-live doctor          # 检查这台电脑能不能用
```

制作时不要移动或遮住 WPS 窗口，不然鼠标的位置会对不上。

## 写自己的 PPT

```python
from wpslive import Studio

s = Studio(cursors=8, background='0B1020')
s.text(2, 2, 26, 3, '第一页', size=60, bold=True)
s.shape(2, 9, 8, 5, 'round', fill='5AA9FF', fill2='1B2440', key='card', name='!!card')
s.text(2.6, 9.6, 6, 1.6, '卡片', size=24, after='card')   # 等卡片画好再写字
s.next_page()

s.shape(2, 4, 28, 12, 'round', fill='5AA9FF', fill2='1B2440', name='!!card')   # 同名，放映时会平滑变大
s.finish('我的演示.pptx')
```

单位是厘米，一页是 33.87 × 19.05。

| 方法 | 作用 |
|---|---|
| `text` | 文字框 |
| `shape` | 矩形 `rect`、圆角 `round`、三角 `triangle`、椭圆 `ellipse`，可加渐变、描边、发光、旋转 |
| `image` | 图片 |
| `table` | 表格，每一格分给不同的鼠标 |
| `arrow` / `dots` | 箭头 / 一串小圆点 |
| `background` / `notes` | 背景图 / 备注 |
| `next_page` | 做完这一页，新建下一页 |
| `finish` | 保存并放映；`play=False` 只保存 |

每件活都可以加 `key='名字'`、`after='名字'`（等那件做完再做）和 `pri=数字`（越大越先做）。完整例子见 [`examples/`](examples/)。

## 原理

内容由 [pywpsrpc](https://github.com/timxx/pywpsrpc) 通过 WPS 官方的二次开发接口写入，和 Windows 上用 VBA 操作是同一套东西。屏幕上的鼠标是画在窗口上方的透明小窗口，由一个程序统一调度，跟着各自正在做的元素走。它们不接收点击，也不占用你真正的鼠标。

## 已知限制

- 在 Fedora 45、GNOME（Wayland）、WPS 12.1.2 上测试过，其他环境还没试
- Linux 版 WPS 的渐变接口不起作用，这里用渐变图片填充代替
- 每页的背景要先用纯色，程序靠它在窗口里找到页面的位置；背景图用 `background()` 加

## 来源与致谢

**思路来源**

- [yb2460/harness-anything](https://github.com/yb2460/harness-anything)（MIT）：Windows 上用程序实时操控 WPS 的项目。“让 WPS 当场把 PPT 做出来”和“很多个鼠标同时工作”的想法来自它和它的演示视频。开发前阅读过它的 WPS 部分源码（`WPS/ppt-engine`）。它通过 Windows 的 COM 接口工作，不能直接在 Linux 上运行，所以本项目为 Linux 重新编写，没有复制它的代码。

**运行时依赖**

| 项目 | 用来做什么 | 许可 |
|---|---|---|
| [timxx/pywpsrpc](https://github.com/timxx/pywpsrpc) | 在 Linux 上调用 WPS，所有内容都经它写入 | MIT |
| [python-xlib](https://github.com/python-xlib/python-xlib) | 画屏幕上的鼠标、找到 WPS 窗口 | LGPL-2.1 或更新 |
| [Pillow](https://github.com/python-pillow/Pillow) | 处理图片和渐变 | MIT-CMU |
| [WPS Office](https://www.wps.cn/product/wpslinux) | 被操作的软件本身，需自行安装 | 专有软件 |

前三项由安装脚本从 PyPI 下载，本仓库不包含它们的代码。

**本项目自己写的部分**：多鼠标的任务池和调度、鼠标的绘制与跟随、画布定位、独立配置的安装方式，以及《太阳系》演示。

**素材**

- 行星贴图：[Solar System Scope](https://www.solarsystemscope.com/textures/)，CC BY 4.0，基于 NASA 影像
- 行星数据：参考 [NASA 行星资料表](https://nssdc.gsfc.nasa.gov/planetary/factsheet/)

## 许可

代码：[GPL-3.0](LICENSE)。

`examples/assets/planets` 里的行星图由 [Solar System Scope](https://www.solarsystemscope.com/textures/) 的贴图渲染而成，原贴图基于 NASA 影像，许可为 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。使用时请保留署名。

本项目与金山办公没有关系。WPS 是其各自所有者的商标。
