"""Tick boxes that show in a dark theme."""

from qgis.PyQt.QtGui import QColor, QPalette
from qgis.PyQt.QtWidgets import QApplication, QCheckBox, QRadioButton

# Qt's Fusion style draws a box's outline from its widget's Window colour, made darker
# (QFusionStyle: outline = window.darker(140), then lighter(110)): on a dark theme it is
# darker than the background, and an empty box cannot be seen. These widgets do not paint
# their Window colour themselves, so a lighter one only changes the outline: this gives
# a middle grey (about #979797), visible in a dark theme as in a light one.
WINDOW_FOR_OUTLINE = "#c0c0c0"


def is_dark():
    return QApplication.palette().color(QPalette.ColorRole.Window).lightness() < 128


def _outline(widget):
    palette = widget.palette()
    palette.setColor(QPalette.ColorRole.Window, QColor(WINDOW_FOR_OUTLINE))
    widget.setPalette(palette)


def show_boxes(root, *lists):
    """In a dark theme, make the empty boxes visible: the tick boxes and radio buttons in
    root (a widget), and those of the items of the given lists or trees. To be called
    once they are created."""
    if not is_dark():
        return
    boxes = root.findChildren(QCheckBox) + root.findChildren(QRadioButton)
    for box in boxes + ([root] if isinstance(root, QCheckBox) else []):
        _outline(box)
    for view in lists:
        header = view.header() if hasattr(view, "header") else None
        kept = QPalette(header.palette()) if header is not None else None
        _outline(view)
        if header is not None:
            header.setPalette(kept)
