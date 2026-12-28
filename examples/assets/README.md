# 行星图

`planets/` 由 `render.py` 用 Solar System Scope 的贴图渲染而成（加了光影、大气和土星环，并缩放裁切）。
来源：https://www.solarsystemscope.com/textures/ ，许可 CC BY 4.0，基于 NASA 影像。

重新渲染：把 2K 贴图下载到 `textures/`（土星环命名为 `ring.png`），安装 numpy 和 Pillow，再运行 `python3 render.py`。
