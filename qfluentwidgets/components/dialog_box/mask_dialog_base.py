# coding:utf-8
from PySide6.QtCore import (QEasingCurve, QEvent, QPoint, QPointF, QRect, QRectF,
                            QSize, QSizeF, Qt, QVariantAnimation)
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap, QRegion, QResizeEvent
from PySide6.QtWidgets import (QDialog, QFrame, QGraphicsDropShadowEffect,
                               QGraphicsPixmapItem, QGraphicsScene, QHBoxLayout,
                               QStyle, QStyleOption, QWidget)

from ...common.animation import FluentAnimation
from ...common.config import isDarkTheme

FADE_IN_DURATION = 200
FADE_OUT_DURATION = 100
SLIDE_DURATION = 300
FADE_IN_CURVE = QEasingCurve(QEasingCurve.Type.InSine)
SLIDE_IN_CURVE = FluentAnimation.createBezierCurve(0, 0, 0, 1)
SLIDE_OUT_CURVE = FluentAnimation.createBezierCurve(0.8, 0, 0.78, 1)


def toSlideOffset(dialog: 'MaskDialogBase') -> QPoint:
    panel = dialog.widget.geometry()
    return {
        Qt.Edge.LeftEdge: QPoint(-panel.right() - 1, 0),
        Qt.Edge.RightEdge: QPoint(dialog.width() - panel.left(), 0),
        Qt.Edge.TopEdge: QPoint(0, -panel.bottom() - 1),
        Qt.Edge.BottomEdge: QPoint(0, dialog.height() - panel.top()),
    }.get(dialog.slideEdge, QPoint())


def buildPixmap(size: QSize, ratio: float) -> QPixmap:
    pixmap = QPixmap(size * ratio)
    pixmap.setDevicePixelRatio(ratio)
    pixmap.fill(Qt.GlobalColor.transparent)
    return pixmap


def buildBackdrop(dialog: 'MaskDialogBase', isClosing: bool) -> QPixmap:
    # 打开时对话框还没画过，后备缓冲里就是底下的画面，直接复制最快
    if not isClosing:
        window = dialog.window()
        store = window.backingStore() if window is not None else None
        image = None if store is None or store.size().isEmpty() else store.paintDevice()
        if isinstance(image, QImage):
            ratio = window.devicePixelRatioF()
            rect = QRect(dialog.mapTo(window, QPoint(0, 0)) * ratio, dialog.size() * ratio)
            pixmap = QPixmap.fromImage(image.copy(rect))
            pixmap.setDevicePixelRatio(ratio)
            return pixmap

    pixmap = buildPixmap(dialog.size(), dialog.devicePixelRatioF())
    parent = dialog.parentWidget()
    if parent is None:
        return pixmap
    origin = -dialog.pos()
    parent.render(pixmap, origin, QRegion(), QWidget.RenderFlag(0))
    # 不画盖在对话框上面的兄弟控件，如 InfoBar
    for child in parent.children():
        if child is dialog:
            break
        if isinstance(child, QWidget) and child.isVisible() and not child.isWindow():
            child.render(pixmap, origin + child.pos(), QRegion(), QWidget.RenderFlag.DrawChildren)
    return pixmap


def buildPanel(dialog: 'MaskDialogBase') -> tuple[QPoint, QPixmap]:
    panel = dialog.widget
    shadow = dialog._shadowLayer
    hasShadow = shadow.isVisible() and not shadow._pixmap.isNull()
    bounds = panel.geometry() | shadow.geometry() if hasShadow else panel.geometry()
    pixmap = buildPixmap(bounds.size(), dialog.devicePixelRatioF())

    if hasShadow:
        painter = QPainter(pixmap)
        painter.drawPixmap(shadow.pos() - bounds.topLeft(), shadow._pixmap)
        painter.end()

    # 不传 DrawWindowBackground，避免把圆角外区域填成不透明矩形底色
    panel.render(
        pixmap,
        panel.pos() - bounds.topLeft(),
        QRegion(),
        QWidget.RenderFlag.DrawChildren,
    )
    return bounds.topLeft(), pixmap


class AnimationLayer(QWidget):

    def __init__(
        self,
        parent: QWidget,
        backdrop: QPixmap,
        maskColor: QColor,
        panel: QPixmap,
        panelPos: QPoint,
        slideOffset: QPoint,
        isClosing: bool,
        onFinished,
    ):
        super().__init__(parent)
        self._isClosing = isClosing
        self._backdrop = backdrop
        self._maskColor = QColor(maskColor)
        self._panel = panel
        self._panelPos = panelPos
        self._slideOffset = slideOffset

        if not slideOffset.isNull():
            duration = SLIDE_DURATION
        elif isClosing:
            duration = FADE_OUT_DURATION
        else:
            duration = FADE_IN_DURATION

        self._animation = QVariantAnimation(self, startValue=0.0, endValue=float(duration), duration=duration)
        self._animation.valueChanged.connect(self.update)
        self._animation.finished.connect(onFinished)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setGeometry(parent.rect())
        self._animation.start()
        self.show()
        # polish 会清掉这个属性，所以在 show 之后设置
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self.raise_()

    def _toFrame(self, ms: float) -> tuple[float, float, QPoint]:
        if not self._isClosing:
            opacity = FADE_IN_CURVE.valueForProgress(min(ms / FADE_IN_DURATION, 1.0))
            offset = self._slideOffset * (1 - SLIDE_IN_CURVE.valueForProgress(ms / SLIDE_DURATION))
            return opacity, opacity, offset
        if self._slideOffset.isNull():
            opacity = 1 - ms / FADE_OUT_DURATION
            return opacity, opacity, QPoint()
        progress = ms / SLIDE_DURATION
        return 1 - progress, 1.0, self._slideOffset * SLIDE_OUT_CURVE.valueForProgress(progress)

    def paintEvent(self, e) -> None:
        maskOpacity, panelOpacity, panelOffset = self._toFrame(self._animation.currentValue())
        painter = QPainter(self)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        painter.drawPixmap(0, 0, self._backdrop)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
        maskColor = QColor(self._maskColor)
        maskColor.setAlphaF(maskColor.alphaF() * maskOpacity)
        painter.fillRect(self.rect(), maskColor)
        painter.setOpacity(panelOpacity)
        painter.drawPixmap(self._panelPos + panelOffset, self._panel)


def buildShadowPixmap(panel: QWidget, ratio: float, blurRadius: float, offset, color: QColor):
    size = panel.size()
    source = buildPixmap(size, ratio)
    opt = QStyleOption()
    opt.initFrom(panel)
    painter = QPainter(source)
    panel.style().drawPrimitive(QStyle.PE_Widget, opt, painter, panel)
    painter.end()

    effect = QGraphicsDropShadowEffect()
    effect.setBlurRadius(blurRadius)
    effect.setOffset(*offset)
    effect.setColor(color)
    bounds = effect.boundingRectFor(QRectF(QPointF(0, 0), QSizeF(size))).toAlignedRect()

    scene = QGraphicsScene()
    item = QGraphicsPixmapItem(source)
    item.setGraphicsEffect(effect)
    scene.addItem(item)

    pixmap = buildPixmap(bounds.size(), ratio)
    out = QPainter(pixmap)
    scene.render(out, QRectF(QPointF(0, 0), QSizeF(bounds.size())), QRectF(bounds))
    out.setCompositionMode(QPainter.CompositionMode_DestinationOut)
    out.drawPixmap(-bounds.left(), -bounds.top(), source)
    out.end()
    return bounds, pixmap


class ShadowLayer(QWidget):
    """Cached sibling shadow so QGraphicsEffect does not block child scroll blitting."""

    def __init__(self, panel: QWidget, parent: QWidget):
        super().__init__(parent)
        self._panel = panel
        self._blurRadius = 0.0
        self._offset = (0.0, 0.0)
        self._color = QColor()
        self._origin = QPoint()
        self._panelSize = QSize()
        self._pixmap = QPixmap()
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def set(self, blurRadius, offset, color):
        self._blurRadius = float(blurRadius)
        self._offset = (float(offset[0]), float(offset[1]))
        self._color = QColor(color)
        self.refresh(force=True)

    def refresh(self, force: bool = False):
        panel = self._panel
        if panel.parentWidget() is not self.parentWidget() or not panel.isVisible() or panel.size().isEmpty():
            self.hide()
            return

        ratio = self.devicePixelRatioF()
        if force or self._pixmap.isNull() or self._panelSize != panel.size() or self._pixmap.devicePixelRatio() != ratio:
            bounds, self._pixmap = buildShadowPixmap(panel, ratio, self._blurRadius, self._offset, self._color)
            self._origin = bounds.topLeft()
            self._panelSize = panel.size()
            self.resize(bounds.size())

        self.move(panel.pos() + self._origin)
        if not self.isVisible():
            self.stackUnder(panel)
            self.show()

    def paintEvent(self, e):
        if not self._pixmap.isNull():
            QPainter(self).drawPixmap(0, 0, self._pixmap)


class MaskDialogBase(QDialog):
    """ Dialog box base class with a mask """

    slideEdge = None

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._isClosableOnMaskClicked = False
        self._isDraggable = False
        self._dragPos = QPoint()
        self._hBoxLayout = QHBoxLayout(self)
        self.windowMask = QWidget(self)

        # dialog box in the center of mask, all widgets take it as parent
        self.widget = QFrame(self, objectName='centerWidget')
        self._shadowLayer = ShadowLayer(self.widget, self)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(0, 0, parent.width(), parent.height())

        self.windowMask.resize(self.size())
        c = 0 if isDarkTheme() else 255
        self.setMaskColor(QColor(c, c, c, 153))
        self._hBoxLayout.addWidget(self.widget)
        self.setShadowEffect()

        self._aniLayer = None
        self.windowMask.installEventFilter(self)
        self.widget.installEventFilter(self)

    def _installHostWindowFilter(self):
        win = self.window()
        if win is not None and win is not self:
            win.installEventFilter(self)

    def _removeHostWindowFilter(self):
        win = self.window()
        if win is not None and win is not self:
            win.removeEventFilter(self)

    def setShadowEffect(self, blurRadius=60, offset=(0, 10), color=QColor(0, 0, 0, 100)):
        """ add shadow to dialog """
        self._shadowLayer.set(blurRadius, offset, color)

    def setMaskColor(self, color: QColor):
        """ set the color of mask """
        self._maskColor = QColor(color)
        self.windowMask.setStyleSheet(
            f'background: rgba({color.red()}, {color.green()}, {color.blue()}, {color.alpha()})'
        )

    def _startAnimation(self, isClosing: bool) -> None:
        self._stopAnimation()
        backdrop = buildBackdrop(self, isClosing)
        panelPos, panel = buildPanel(self)
        # 对话框声明不透明，Qt 就不再重画底下的页面
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self._aniLayer = AnimationLayer(
            self,
            backdrop=backdrop,
            maskColor=self._maskColor,
            panel=panel,
            panelPos=panelPos,
            slideOffset=toSlideOffset(self),
            isClosing=isClosing,
            onFinished=self._onCloseAniFinished if isClosing else self._stopAnimation,
        )

    def _stopAnimation(self) -> None:
        layer = self._aniLayer
        if layer is None:
            return
        self._aniLayer = None
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, False)
        layer._animation.stop()
        layer.hide()
        layer.deleteLater()

    def showEvent(self, e):
        self._installHostWindowFilter()
        QDialog.showEvent(self, e)
        if self.layout() is not None:
            self.layout().activate()
        if not self.size().isEmpty():
            self._startAnimation(isClosing=False)

    def hideEvent(self, e):
        self._stopAnimation()
        self._removeHostWindowFilter()
        super().hideEvent(e)

    def done(self, code):
        if self._aniLayer is not None and self._aniLayer._isClosing:
            return
        if not self.isVisible() or self.size().isEmpty():
            QDialog.done(self, code)
            return
        self.setResult(code)
        self._startAnimation(isClosing=True)

    def _onCloseAniFinished(self):
        self._stopAnimation()
        QDialog.done(self, self.result())

    def isClosableOnMaskClicked(self):
        return self._isClosableOnMaskClicked

    def setClosableOnMaskClicked(self, isClosable: bool):
        self._isClosableOnMaskClicked = isClosable

    def setDraggable(self, draggable: bool):
        self._isDraggable = draggable

    def isDraggable(self) -> bool:
        return self._isDraggable

    def resizeEvent(self, e):
        self.windowMask.resize(self.size())

    def eventFilter(self, obj, e: QEvent):
        if obj is self.window():
            if e.type() == QEvent.Resize:
                re = QResizeEvent(e)
                self.resize(re.size())
        elif obj is self.windowMask:
            if e.type() == QEvent.MouseButtonRelease and e.button() == Qt.LeftButton \
                    and self.isClosableOnMaskClicked():
                self.reject()
        elif obj is self.widget:
            eventType = e.type()
            if eventType == QEvent.StyleChange:
                self._shadowLayer.refresh(force=True)
            elif eventType in (QEvent.Move, QEvent.Resize, QEvent.Show, QEvent.Hide, QEvent.ParentChange):
                self._shadowLayer.refresh()

            if self.isDraggable():
                if eventType == QEvent.MouseButtonPress and e.button() == Qt.LeftButton:
                    if not self.widget.childrenRegion().contains(e.pos()):
                        self._dragPos = e.pos()
                        return True
                elif eventType == QEvent.MouseMove and not self._dragPos.isNull():
                    pos = self.widget.pos() + e.pos() - self._dragPos
                    pos.setX(max(0, min(pos.x(), self.width() - self.widget.width())))
                    pos.setY(max(0, min(pos.y(), self.height() - self.widget.height())))

                    self.widget.move(pos)
                    return True
                elif eventType == QEvent.MouseButtonRelease:
                    self._dragPos = QPoint()

        return super().eventFilter(obj, e)
