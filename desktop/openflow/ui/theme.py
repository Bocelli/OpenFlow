"""OpenFlow Desktop - token di design.

Direzione: banco di registrazione. Grafite caldo, alluminio spento.
Un solo accento (ambra di segnale). Rosso solo per registrazione ed errore.
Verde spento solo per il successo.
"""

import os
import tempfile

from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QColor, QImage, QPainter, QPen

# Superfici
BG = QColor("#121110")
SURFACE = QColor("#1A1917")
SURFACE_HIGH = QColor("#232220")
FIELD = QColor("#151413")
HAIRLINE = QColor("#2C2A27")
HAIRLINE_STRONG = QColor("#3A3733")

# Testi
TEXT = QColor("#F2EFE9")
TEXT_SECONDARY = QColor("#A9A39B")
TEXT_MUTED = QColor("#726D66")

# Accenti
AMBER = QColor("#E8A45C")        # segnale: azione primaria, selezione, elaborazione
AMBER_HOVER = QColor("#F0B573")
AMBER_PRESSED = QColor("#D39450")
AMBER_CONTAINER = QColor("#2A2118")
ON_AMBER = QColor("#1E1408")
RED = QColor("#E5695F")          # registrazione, errore
GREEN = QColor("#7FB89A")        # successo

# Nomi leggibili degli stili (niente maiuscole forzate)
PRESET_NAMES = {
    "casual": "Naturale",
    "professional": "Formale",
    "concise": "Sintesi",
    "technical": "Tecnico",
}

# Alias retro-compatibili per i moduli che importano i vecchi nomi
MD3_SURFACE = BG
MD3_SURFACE_CONTAINER_LOW = SURFACE
MD3_SURFACE_CONTAINER_HIGH = SURFACE_HIGH
MD3_PRIMARY = AMBER
MD3_PRIMARY_CONTAINER = AMBER_CONTAINER
MD3_ON_PRIMARY_CONTAINER = TEXT
MD3_AMBER = AMBER
MD3_AMBER_CONTAINER = AMBER_CONTAINER
MD3_ERROR = RED
MD3_OUTLINE = HAIRLINE_STRONG
MD3_OUTLINE_VARIANT = HAIRLINE
MD3_ON_SURFACE = TEXT
MD3_ON_SURFACE_VARIANT = TEXT_SECONDARY
PRESET_M3_PALETTE = {
    key: {"text": TEXT_SECONDARY, "container": SURFACE_HIGH, "border": HAIRLINE_STRONG, "name": name}
    for key, name in PRESET_NAMES.items()
}


def _check_icon_path() -> str:
    """Genera una volta sola l'icona di spunta per le checkbox e ne restituisce il percorso."""
    path = os.path.join(tempfile.gettempdir(), "openflow_ui_check.png")
    if not os.path.exists(path):
        img = QImage(16, 16, QImage.Format_ARGB32)
        img.fill(Qt.transparent)
        p = QPainter(img)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(ON_AMBER, 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawLine(QPointF(3.5, 8.5), QPointF(6.5, 11.5))
        p.drawLine(QPointF(6.5, 11.5), QPointF(12.5, 4.5))
        p.end()
        img.save(path)
    return path.replace("\\", "/")


def build_stylesheet() -> str:
    check_path = _check_icon_path()
    return f"""
QDialog {{
    background-color: #121110;
    color: #F2EFE9;
    font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
    font-size: 13px;
}}

QWidget {{
    color: #F2EFE9;
    font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
}}

QLabel {{ background: transparent; }}

/* Tab sobrie */
QTabWidget::pane {{
    border: none;
    background: transparent;
    top: 12px;
}}

QTabBar {{
    background: transparent;
    qproperty-drawBase: 0;
}}

QTabBar::tab {{
    background-color: transparent;
    color: #A9A39B;
    padding: 7px 12px;
    margin-right: 2px;
    border-radius: 8px;
    font-weight: 500;
    font-size: 12px;
    border: 1px solid transparent;
}}

QTabBar::tab:selected {{
    background-color: #232220;
    color: #F2EFE9;
    border: 1px solid #2C2A27;
}}

QTabBar::tab:hover:!selected {{
    color: #F2EFE9;
}}

/* Sezioni */
QGroupBox {{
    background-color: #1A1917;
    border: 1px solid #2C2A27;
    border-radius: 12px;
    margin-top: 20px;
    padding: 16px 16px 14px 16px;
    font-weight: 500;
    color: #A9A39B;
    font-size: 12px;
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 0 4px;
    background-color: #121110;
    border-radius: 4px;
    color: #A9A39B;
    font-weight: 500;
    font-size: 12px;
}}

/* Campi */
QLineEdit, QComboBox, QSpinBox, QTextEdit {{
    background-color: #151413;
    border: 1px solid #2C2A27;
    border-radius: 8px;
    padding: 8px 12px;
    color: #F2EFE9;
    font-size: 13px;
    selection-background-color: #3A2C1C;
    selection-color: #F2EFE9;
}}

QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QTextEdit:hover {{
    border-color: #3A3733;
}}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus {{
    border: 1px solid #E8A45C;
}}

QComboBox::drop-down {{
    border: none;
    width: 26px;
}}

QComboBox QAbstractItemView {{
    background-color: #232220;
    border: 1px solid #2C2A27;
    selection-background-color: #2E2B27;
    selection-color: #F2EFE9;
    color: #F2EFE9;
    padding: 4px;
    outline: none;
}}

/* Pulsanti */
QPushButton {{
    background-color: #232220;
    border: 1px solid #2C2A27;
    border-radius: 8px;
    padding: 8px 16px;
    color: #F2EFE9;
    font-weight: 500;
    font-size: 13px;
}}

QPushButton:hover {{
    background-color: #2C2A27;
    border-color: #3A3733;
}}

QPushButton:pressed {{
    background-color: #1A1917;
}}

QPushButton:disabled {{
    color: #726D66;
    background-color: #1A1917;
}}

QPushButton#PrimaryButton {{
    background-color: #E8A45C;
    color: #1E1408;
    border: 1px solid #E8A45C;
    font-weight: 600;
}}

QPushButton#PrimaryButton:hover {{
    background-color: #F0B573;
    border-color: #F0B573;
}}

QPushButton#PrimaryButton:pressed {{
    background-color: #D39450;
    border-color: #D39450;
}}

QPushButton#TonalButton {{
    background-color: #232220;
    color: #F2EFE9;
    border: 1px solid #2C2A27;
}}

/* Checkbox */
QCheckBox {{
    spacing: 10px;
    color: #F2EFE9;
    font-size: 13px;
}}

QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #3A3733;
    background-color: #151413;
}}

QCheckBox::indicator:hover {{
    border-color: #726D66;
}}

QCheckBox::indicator:checked {{
    background-color: #E8A45C;
    border-color: #E8A45C;
    image: url({check_path});
}}

/* Slider */
QSlider::groove:horizontal {{
    border: none;
    height: 4px;
    background: #2C2A27;
    border-radius: 2px;
}}

QSlider::sub-page:horizontal {{
    background: #E8A45C;
    border-radius: 2px;
}}

QSlider::handle:horizontal {{
    background: #F2EFE9;
    border: none;
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 7px;
}}

QSlider::handle:horizontal:hover {{
    background: #FFFFFF;
}}

/* Barra di scorrimento */
QScrollBar:vertical {{
    background: transparent;
    width: 6px;
    margin: 4px;
}}

QScrollBar::handle:vertical {{
    background: #3A3733;
    min-height: 24px;
    border-radius: 3px;
}}

QScrollBar::handle:vertical:hover {{
    background: #726D66;
}}
"""


MATERIAL3_STYLE = build_stylesheet()
