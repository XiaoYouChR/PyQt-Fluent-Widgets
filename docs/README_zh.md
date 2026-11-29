<p align="center">
  <img width="18%" align="center" src="https://raw.githubusercontent.com/zhiyiYo/PyQt-Fluent-Widgets/master/docs/source/_static/logo.png" alt="logo">
</p>

<h1 align="center">
  PySide6-Fluent-Widgets (XiaoYouChR Fork)
</h1>

<p align="center">
  <a href="https://github.com/zhiyiYo/PyQt-Fluent-Widgets">PyQt-Fluent-Widgets</a> 的 PySide6 维护分支，为 <a href="https://github.com/XiaoYouChR/Ghost-Downloader-3">Ghost Downloader 3</a> 优化启动速度、内存占用与控件稳定性。
</p>

<div align="center">

[![Version](https://img.shields.io/github/v/tag/XiaoYouChR/PyQt-Fluent-Widgets?color=%2334D058&label=Version)](https://github.com/XiaoYouChR/PyQt-Fluent-Widgets/tags)
[![PySide6](https://img.shields.io/badge/PySide6-6.x-41CD52)](https://doc.qt.io/qtforpython-6/)
[![GPLv3](https://img.shields.io/badge/License-GPLv3-blue?color=%234ec820)](../LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Win32%20%7C%20Linux%20%7C%20macOS-blue?color=%234ec820)]()

</div>

<p align="center">
  <a href="../README.md">English</a> | 简体中文 | <a href="https://qfluentwidgets.com/zh/">上游文档</a>
</p>

<p align="center">
  <a href="https://github.com/XiaoYouChR/Ghost-Downloader-3">
    <img src="./source/_static/Interface.jpg" alt="Ghost Downloader 3">
  </a>
</p>

## 主要改动

基于上游 `PySide6` `v1.11.3`。版本 tag 采用四段号：`v1.11.3.3` 表示上游 `v1.11.3` 加本分支第 `3` 次修订。

- **显式生命周期**：调用 `qfluentwidgets.load(app)` 加载资源与样式。应用退出时自动调用 `unload()` 清理。
- **更快启动、更低内存**：用二进制 `resource.rcc` 替代 9.8 万行的 `resource.py`。顶层符号按需导出。移除未使用的演示图片。
- **应用级 QSS**：将 16 份控件样式移至 `QApplication` 级。修复未初始化控件被重置字体，以及 macOS 按钮边距异常。
- **更低运行开销**：用 Qt 6 `colorScheme` 替代主题轮询。控件隐藏时暂停动画。缓存内置 SVG 渲染器。
- **更流畅的 MaskDialog**：用缓存兄弟层绘制阴影，避免阻断滚动平移。新增边缘滑入滑出动画（`slideEdge`），修复关闭时崩溃。
- **内存泄漏与 PySide6 6.10 修复**：修复 5 处 Delegate 内存泄漏。将 `QListWidgetItem` 所有权留在 Python 侧，避免 Shiboken 包装器失效。

## 安装

使用 `uv`：

```shell
uv add "pyside6-fluent-widgets @ git+https://github.com/XiaoYouChR/PyQt-Fluent-Widgets.git@v1.11.3.3"
```

或在 `pyproject.toml` 中固定版本：

```toml
[project]
dependencies = ["pyside6-fluent-widgets>=1.11.3.3"]

[tool.uv.sources]
pyside6-fluent-widgets = { git = "https://github.com/XiaoYouChR/PyQt-Fluent-Widgets.git", tag = "v1.11.3.3" }
```

使用 `pip`：

```shell
# 轻量版
pip install "git+https://github.com/XiaoYouChR/PyQt-Fluent-Widgets.git@v1.11.3.3"

# 完整版（包含 AcrylicLabel 依赖）
pip install "PySide6-Fluent-Widgets[full] @ git+https://github.com/XiaoYouChR/PyQt-Fluent-Widgets.git@v1.11.3.3"
```

> [!WARNING]
> 请勿将本分支与上游 `PyQt-Fluent-Widgets`、`PyQt6-Fluent-Widgets`、`PySide2-Fluent-Widgets` 或 `PySide6-Fluent-Widgets` 同时安装。它们的包名均为 `qfluentwidgets`。

## 快速上手

本分支不会在 `import` 时加载资源。创建 `QApplication` 后调用一次 `qfluentwidgets.load(app)`：

```python
import sys
from PySide6.QtWidgets import QApplication
import qfluentwidgets
from qfluentwidgets import PushButton

app = QApplication(sys.argv)
qfluentwidgets.load(app)

button = PushButton("Hello Fluent")
button.show()
sys.exit(app.exec())
```

注意事项：

- **生命周期**：`load(app)` 会把 `unload()` 绑定到 `app.aboutToQuit`。在测试中反复重建 `QApplication` 时，请手动调用 `qfluentwidgets.unload()`。
- **演示图片**：`qfluentwidgets/_rc/images/controls/` 下的图片已移除。
- **滑入滑出弹窗**：在 `MaskDialogBase` 子类上设置 `dialog.slideEdge = Qt.Edge.RightEdge`（可选 `LeftEdge`、`TopEdge`、`BottomEdge`）即可启用边缘滑入滑出。

## 开发与测试

```shell
# 重建懒导出表、resource.rcc 并执行分支检查
python tools/build_fork.py

# 运行单元测试
pytest
```

## 许可证与致谢

- 上游项目：[zhiyiYo/PyQt-Fluent-Widgets](https://github.com/zhiyiYo/PyQt-Fluent-Widgets)（[文档](https://qfluentwidgets.com/zh/)）
- 许可证：沿用上游双许可，非商业用途遵循 [GPLv3](../LICENSE)。Copyright © 2021 by zhiyiYo.
- 问题反馈：[GitHub Issues](https://github.com/XiaoYouChR/PyQt-Fluent-Widgets/issues)
- 驱动项目：[XiaoYouChR/Ghost-Downloader-3](https://github.com/XiaoYouChR/Ghost-Downloader-3)
