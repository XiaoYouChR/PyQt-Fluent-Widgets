<p align="center">
  <img width="18%" align="center" src="https://raw.githubusercontent.com/zhiyiYo/PyQt-Fluent-Widgets/master/docs/source/_static/logo.png" alt="logo">
</p>

<h1 align="center">
  PySide6-Fluent-Widgets (XiaoYouChR Fork)
</h1>

<p align="center">
  A faster, cleaner PySide6 fork of <a href="https://github.com/zhiyiYo/PyQt-Fluent-Widgets">PyQt-Fluent-Widgets</a>, maintained for <a href="https://github.com/XiaoYouChR/Ghost-Downloader-3">Ghost Downloader 3</a>.
</p>

<div align="center">

[![Version](https://img.shields.io/github/v/tag/XiaoYouChR/PyQt-Fluent-Widgets?color=%2334D058&label=Version)](https://github.com/XiaoYouChR/PyQt-Fluent-Widgets/tags)
[![PySide6](https://img.shields.io/badge/PySide6-6.x-41CD52)](https://doc.qt.io/qtforpython-6/)
[![GPLv3](https://img.shields.io/badge/License-GPLv3-blue?color=%234ec820)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Win32%20%7C%20Linux%20%7C%20macOS-blue?color=%234ec820)]()

</div>

<p align="center">
  English | <a href="docs/README_zh.md">简体中文</a> | <a href="https://qfluentwidgets.com/">Upstream Docs</a>
</p>

<p align="center">
  <a href="https://github.com/XiaoYouChR/Ghost-Downloader-3">
    <img src="docs/source/_static/Interface.jpg" alt="Ghost Downloader 3">
  </a>
</p>

## What Changed

Based on upstream `PySide6` `v1.11.3`. Tags use four parts: `v1.11.3.3` means upstream `v1.11.3` plus fork revision `3`.

- **Explicit lifecycle**: Call `qfluentwidgets.load(app)` to load resources and stylesheets. `unload()` runs automatically when the app quits.
- **Faster startup, less memory**: Uses a binary `resource.rcc` instead of the 98k-line `resource.py`. Exports load on demand. Unused demo images are removed.
- **Application-level QSS**: Moves 16 widget stylesheets to `QApplication`. Fixes font resets on unpolished widgets and button margins on macOS.
- **Lower runtime overhead**: Uses Qt 6 `colorScheme` instead of polling. Pauses animations on hidden widgets. Caches built-in SVG renderers.
- **Smoother MaskDialog**: Draws shadows on a cached sibling layer so scroll areas stay fast. Adds edge slide animations (`slideEdge`) and fixes close-time crashes.
- **Leak and PySide6 6.10 fixes**: Fixes 5 delegate memory leaks. Keeps `QListWidgetItem` ownership in Python to avoid stale Shiboken wrappers.

## Install

With `uv`:

```shell
uv add "pyside6-fluent-widgets @ git+https://github.com/XiaoYouChR/PyQt-Fluent-Widgets.git@v1.11.3.3"
```

Or in `pyproject.toml`:

```toml
[project]
dependencies = ["pyside6-fluent-widgets>=1.11.3.3"]

[tool.uv.sources]
pyside6-fluent-widgets = { git = "https://github.com/XiaoYouChR/PyQt-Fluent-Widgets.git", tag = "v1.11.3.3" }
```

With `pip`:

```shell
# Lite version
pip install "git+https://github.com/XiaoYouChR/PyQt-Fluent-Widgets.git@v1.11.3.3"

# Full version (adds AcrylicLabel dependencies)
pip install "PySide6-Fluent-Widgets[full] @ git+https://github.com/XiaoYouChR/PyQt-Fluent-Widgets.git@v1.11.3.3"
```

> [!WARNING]
> Do not install this fork with upstream `PyQt-Fluent-Widgets`, `PyQt6-Fluent-Widgets`, `PySide2-Fluent-Widgets`, or `PySide6-Fluent-Widgets`. They share the `qfluentwidgets` package name.

## Quick Start

This fork does not load resources on import. Call `qfluentwidgets.load(app)` once after you create `QApplication`:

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

Key notes:

- **Lifecycle**: `load(app)` connects `unload()` to `app.aboutToQuit`. Call `qfluentwidgets.unload()` manually if you recreate `QApplication` in tests.
- **Demo images**: Files under `qfluentwidgets/_rc/images/controls/` are removed.
- **Slide dialogs**: Set `dialog.slideEdge = Qt.Edge.RightEdge` (or `LeftEdge`, `TopEdge`, `BottomEdge`) on a `MaskDialogBase` subclass to slide in and out.

## Development

```shell
# Rebuild lazy exports, resource.rcc, and run fork checks
python tools/build_fork.py

# Run unit tests
pytest
```

## License & Credits

- Upstream: [zhiyiYo/PyQt-Fluent-Widgets](https://github.com/zhiyiYo/PyQt-Fluent-Widgets) ([Docs](https://qfluentwidgets.com/))
- License: Dual-licensed following upstream. Non-commercial use is under [GPLv3](LICENSE). Copyright © 2021 by zhiyiYo.
- Issues: [GitHub Issues](https://github.com/XiaoYouChR/PyQt-Fluent-Widgets/issues)
- Used by: [XiaoYouChR/Ghost-Downloader-3](https://github.com/XiaoYouChR/Ghost-Downloader-3)
