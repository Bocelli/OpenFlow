"""OpenFlow PC - Material 3 System Tray Icon
Icona nella barra delle applicazioni di Windows con menu rapido, cambio preset al volo e accesso impostazioni.
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QAction, QActionGroup
from PySide6.QtWidgets import QSystemTrayIcon, QMenu

from .theme import MD3_PRIMARY, MD3_SURFACE_CONTAINER_LOW, MD3_OUTLINE_VARIANT


def create_tray_icon_pixmap(color: QColor = MD3_PRIMARY) -> QPixmap:
    """Genera una pixmap vettoriale nitida 32x32 per l'icona della barra di sistema."""
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    # Cerchio di sfondo scuro Material 3
    painter.setBrush(QColor("#1D1B20"))
    painter.setPen(QColor("#36343B"))
    painter.drawEllipse(2, 2, 28, 28)

    # Disegno microfono stilizzato
    painter.setBrush(color)
    painter.setPen(Qt.NoPen)
    # Capsula superiore
    painter.drawRoundedRect(12, 7, 8, 12, 4, 4)

    # Supporto ad arco
    painter.setBrush(Qt.NoBrush)
    painter.setPen(color)
    painter.drawArc(9, 11, 14, 10, 0, -180 * 16)
    # Asta e base
    painter.drawLine(16, 21, 16, 25)
    painter.drawLine(12, 25, 20, 25)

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
        self.setToolTip("OpenFlow Desktop • Dettatura IA (F8)")

        self._build_menu()
        self.activated.connect(self._on_activated)

    def _build_menu(self):
        menu = QMenu()
        menu.setStyleSheet("""
            QMenu {
                background-color: #1D1B20;
                border: 1px solid #36343B;
                color: #E6E0E9;
                padding: 8px;
                border-radius: 12px;
                font-family: 'Segoe UI Variable Display', 'Segoe UI', sans-serif;
                font-size: 13px;
            }
            QMenu::item {
                padding: 8px 24px;
                border-radius: 8px;
            }
            QMenu::item:selected {
                background-color: #36343B;
                color: #86EFAC;
            }
            QMenu::separator {
                height: 1px;
                background-color: #36343B;
                margin: 6px 4px;
            }
        """)

        header_action = QAction("OpenFlow Desktop • Material 3", menu)
        header_action.setEnabled(False)
        menu.addAction(header_action)
        menu.addSeparator()

        act_toggle = QAction("Mostra / Nascondi Pillola", menu)
        act_toggle.triggered.connect(self.on_toggle_island)
        menu.addAction(act_toggle)

        if self.on_toggle_minimize:
            act_minimize = QAction("Riduci a Icona / Espandi Pillola", menu)
            act_minimize.triggered.connect(self.on_toggle_minimize)
            menu.addAction(act_minimize)

        menu.addSeparator()

        preset_menu = menu.addMenu("Stile & Preset Attivo")
        preset_group = QActionGroup(self)
        preset_group.setExclusive(True)

        presets = [
            ("casual", "Casual (Naturale)"),
            ("professional", "Professional (Formale)"),
            ("concise", "Concise (Sintetico)"),
            ("technical", "Technical (Code & Tech)")
        ]
        active_preset = self.config.get("active_preset", "casual")

        for key, label in presets:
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
        self.showMessage("OpenFlow", f"Stile impostato su: {preset_key.upper()}", QSystemTrayIcon.Information, 1200)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self.on_open_settings()
        elif reason == QSystemTrayIcon.Trigger:
            self.on_toggle_island()

    def _quit_app(self):
        from PySide6.QtWidgets import QApplication
        QApplication.quit()
