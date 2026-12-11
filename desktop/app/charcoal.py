from pathlib import Path
import os
from PySide6.QtGui import QFontDatabase, QFont, QIcon, QPixmap, QPainter, QPen, QColor
from PySide6.QtCore import Qt, QPointF, QRectF

STYLE = "\nQWidget { color:#fcf2ff; font-family: Barlow; font-size:15px; }\nQMainWindow, QDialog { background: qradialgradient(cx:0.12,cy:0.05,radius:1.15,fx:0.12,fy:0.05,stop:0 #33243e,stop:0.52 #19141f,stop:1 #0b0a0e); }\nQLabel { background: transparent; }\n#sidebar, #dashboardPanel, #panel, #metricCard { background: qlineargradient(x1:0,y1:0,x2:0.7,y2:1,stop:0 #302839,stop:1 #17141d); border:1px solid #51435c; border-radius:16px; }\n#sidebar { border-radius:20px; }\n#brand { font-family:'Barlow Condensed'; font-size:30px; font-weight:700; }\n#sidebarSubtitle, #userLabel, #pageDescription, #metricTitle, #actionText, #requestLabel { color:#bcaec9; }\n#pageTitle, #dialogTitle { font-family:'Barlow Condensed'; font-size:34px; font-weight:700; }\n#metricValue { font-family:'Barlow Condensed'; font-size:40px; font-weight:700; color:#fff0ff; }\n#sectionTitle { font-family:'Barlow Condensed'; font-size:22px; font-weight:700; }\nQPushButton { background:#28232f; border:1px solid #796786; border-radius:20px; padding:8px 16px; min-height:24px; }\nQPushButton:hover { background:#382a43; border-color:#cbabf8; }\nQPushButton:focus { border:1px solid #f995d2; }\nQPushButton#primaryButton { background:#f09bd9; color:#260f30; border:1px solid #f09bd9; font-weight:700; }\nQPushButton#primaryButton:hover { background:#ffc2e9; }\nQPushButton:disabled, QPushButton#primaryButton:disabled { background:#211c27; color:#bcaec9; border-color:#51435c; }\n#secondaryButton { color:#f995d2; }\n#aiButton { background:#382a43; color:#cbabf8; }\n#dangerButton { color:#ffc4ce; border-color:#a35d78; }\n#sidebar QPushButton { text-align:left; border:1px solid transparent; border-radius:12px; padding:10px 12px; background:transparent; }\n#sidebar QPushButton:hover { background:#382a43; }\n#sidebar QPushButton:checked { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #52405d,stop:1 #302739); border:1px solid #a37ab4; color:#ffdef3; }\nQLineEdit,QTextEdit,QComboBox,QListWidget { background:#0f0d14; border:1px solid #796786; border-radius:12px; padding:8px; selection-background-color:#52405d; }\nQLineEdit:focus,QTextEdit:focus,QComboBox:focus { border-color:#f995d2; }\nQComboBox QAbstractItemView { background:#28232f; color:#fcf2ff; selection-background-color:#52405d; }\nQTableWidget { background:#17141d; alternate-background-color:#211c27; border:1px solid #51435c; border-radius:12px; gridline-color:#302739; selection-background-color:#52405d; selection-color:#fcf2ff; outline:none; }\nQTableWidget::item { padding:5px; border:none; }\nQTableWidget::item:selected { background:#52405d; color:#fcf2ff; }\nQHeaderView::section { background:#28232f; color:#bcaec9; border:none; border-bottom:1px solid #51435c; padding:9px; font-weight:700; }\nQListWidget::item { background:#28232f; border-radius:12px; margin:4px; padding:10px; }\nQProgressBar { background:#403647; border:0; border-radius:8px; min-height:20px; text-align:center; }\nQProgressBar::chunk { background:#a37ab4; border-radius:8px; }\nQScrollBar:vertical { background:transparent; width:10px; margin:0; }\nQScrollBar::handle:vertical { background:#897793; border-radius:5px; min-height:24px; }\nQScrollBar::add-line:vertical,QScrollBar::sub-line:vertical { height:0; }\nQScrollBar::add-page:vertical,QScrollBar::sub-page:vertical { background:transparent; }\n"

STYLE += """
QComboBox { min-height: 24px; padding: 8px 38px 8px 12px; }
QComboBox::drop-down { subcontrol-origin: padding; subcontrol-position: top right; width: 34px; border: none; }
QComboBox QLineEdit { border: none; padding: 0; background: transparent; }
QComboBox QAbstractItemView { border: 1px solid #796786; padding: 5px; outline: none; selection-color: #fcf2ff; selection-background-color: #52405d; }
QComboBox QAbstractItemView::item { min-height: 32px; padding: 6px 12px; }
QTableWidget::item:hover { background: #302739; }
QPushButton#aiButton:disabled { background: #382a43; color: #cbabf8; }
QProgressBar#priorityHigh::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #a35d78,stop:1 #f995d2); }
QProgressBar#priorityMedium::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #796786,stop:1 #cbabf8); }
QProgressBar#priorityLow::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #426c68,stop:1 #87e6b9); }
"""


def nav_icon(index):
    pix = QPixmap(48, 48)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(2, 2)
    pen = QPen(QColor("#cbabf8"), 1.6)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    if index == 0:
        for x in (3, 13):
            for y in (3, 13):
                painter.drawRoundedRect(QRectF(x, y, 8, 8), 1.5, 1.5)
    elif index == 1:
        painter.drawRoundedRect(QRectF(5, 3, 14, 18), 2, 2)
        for y in (8, 12, 16):
            painter.drawLine(QPointF(8, y), QPointF(16, y))
    else:
        painter.drawLine(QPointF(4, 20), QPointF(20, 20))
        for x, y in ((7, 12), (12, 7), (17, 3)):
            painter.drawLine(QPointF(x, 17), QPointF(x, y))
    painter.end()
    pix.setDevicePixelRatio(2)
    return QIcon(pix)


def apply_theme(app):
    folder = Path(os.environ.get("SUPPORTFLOW_CHARCOAL_FONTS", r"E:\Wasatnight-Charcoal\themes\fonts"))
    for name in ("barlow-400.ttf", "barlow-700.ttf", "barlow-condensed-700.ttf"):
        if (folder / name).is_file():
            QFontDatabase.addApplicationFont(str(folder / name))
    app.setStyle("Fusion")
    app.setFont(QFont("Barlow" if "Barlow" in QFontDatabase.families() else "Segoe UI", 11))
    app.setStyleSheet(STYLE)
