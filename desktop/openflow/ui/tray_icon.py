"""OpenFlow Desktop - icona nella barra di sistema."""

from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QAction, QActionGroup, QPen, QBrush
from PySide6.QtWidgets import QSystemTrayIcon, QMenu

from .theme import SURFACE, HAIRLINE_STRONG, TEXT, AMBER, PRESET_NAMES


def create_tray_icon_pixmap(color: QColor = TEXT) -> QPixmap:
    """Icona 32x32: cerchio grafite con misuratore a 5 tacche, tacca centrale ambra."""
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    painter.setBrush(QBrush(SURFACE))
    painter.setPen(QPen(HAIRLINE_STRONG, 1.0))
    painter.drawEllipse(QRectF(2.0, 2.0, 28.0, 28.0))

    bar_w = 2.4
    gap = 2.2
    heights = [5.0, 9.0, 14.0, 9.0, 5.0]
    total = len(heights) * bar_w + (len(heights) - 1) * gap
    start_x = 16.0 - total / 2.0
    painter.setPen(Qt.NoPen)
    for i, h in enumerate(heights):
        bx = start_x + i * (bar_w + gap)
        painter.setBrush(QBrush(AMBER if i == 2 else color))
        painter.drawRoundedRect(QRectF(bx, 16.0 - h / 2.0, bar_w, h), 1.2, 1.2)

    painter.end()
    return pixmap


class OpenFlowTrayIcon(QSystemTrayIcon):
    def __init__(self, config_manager, on_open_settings, on_toggle_island, parent=None,
                 on_toggle_minimize=None, on_preset_changed=None):
        super().__init__(parent)
        self.config = config_manager
        self.on_open_settings = on_open_settings
        self.on_toggle_island = on_toggle_island
        self.on_toggle_minimize = on_toggle_minimize
        self.on_preset_changed = on_preset_changed

        self.setIcon(QIcon(create_tray_icon_pixmap()))
        self.setToolTip("OpenFlow - dettatura vocale")

        self._build_menu()
        self.activated.connect(self._on_activated)

    def _build_menu(self):
        menu = QMenu()
        menu.setStyleSheet("""
            QMenu {
                background-color: #1A1917;
                border: 1px solid #2C2A27;
                color: #F2EFE9;
                padding: 6px;
                border-radius: 8px;
                font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
                font-size: 13px;
            }
            QMenu::item {
                padding: 7px 20px;
                border-radius: 6px;
            }
            QMenu::item:selected {
                background-color: #232220;
                color: #F2EFE9;
            }
            QMenu::item:disabled {
                color: #726D66;
            }
            QMenu::separator {
                height: 1px;
                background-color: #2C2A27;
                margin: 6px 4px;
            }
        """)

        header_action = QAction("OpenFlow", menu)
        header_action.setEnabled(False)
        menu.addAction(header_action)
        menu.addSeparator()

        act_toggle = QAction("Mostra o nascondi pillola", menu)
        act_toggle.triggered.connect(self.on_toggle_island)
        menu.addAction(act_toggle)

        if self.on_toggle_minimize:
            act_minimize = QAction("Riduci a icona o espandi", menu)
            act_minimize.triggered.connect(self.on_toggle_minimize)
            menu.addAction(act_minimize)

        menu.addSeparator()

        preset_menu = menu.addMenu("Stile")
        preset_group = QActionGroup(self)
        preset_group.setExclusive(True)

        active_preset = self.config.get("active_preset", "casual")
        for key, label in PRESET_NAMES.items():
            act = QAction(label, preset_menu, checkable=True)
            if key == active_preset:
                act.setChecked(True)
            act.triggered.connect(lambda checked, k=key: self._on_preset_selected(k))
            preset_group.addAction(act)
            preset_menu.addAction(act)

        menu.addSeparator()

        act_settings = QAction("Impostazioni...", menu)
        act_settings.triggered.connect(self.on_open_settings)
        menu.addAction(act_settings)

        menu.addSeparator()

        act_quit = QAction("Esci", menu)
        act_quit.triggered.connect(self.parent().quit if self.parent() else self._quit_app)
        menu.addAction(act_quit)

        self.setContextMenu(menu)

    def _on_preset_selected(self, preset_key: str):
        self.config.set("active_preset", preset_key)
        if self.on_preset_changed:
            self.on_preset_changed(preset_key)
        label = PRESET_NAMES.get(preset_key, preset_key)
        self.showMessage("OpenFlow", f"Stile: {label}", QSystemTrayIcon.Information, 1200)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self.on_open_settings()
        elif reason == QSystemTrayIcon.Trigger:
            self.on_toggle_island()

    def _quit_app(self):
        from PySide6.QtWidgets import QApplication
        QApplication.quit()
