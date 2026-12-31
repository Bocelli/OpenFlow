"""OpenFlow PC - Material 3 Expressive Design Tokens & Stylesheet
Implementa la palette e le geometrie ufficiali di Google Material Design 3 (M3 Expressive)
con tonal elevation, pill buttons, container adattivi e accenti di stato dinamici.
"""

from PySide6.QtGui import QColor, QFont

# Material 3 Dark Surface Containers
MD3_SURFACE = QColor("#141218")
MD3_SURFACE_CONTAINER_LOWEST = QColor("#0F0D13")
MD3_SURFACE_CONTAINER_LOW = QColor("#1D1B20")
MD3_SURFACE_CONTAINER = QColor("#211F26")
MD3_SURFACE_CONTAINER_HIGH = QColor("#2B2930")
MD3_SURFACE_CONTAINER_HIGHEST = QColor("#36343B")

# Material 3 Tonal Accents
MD3_PRIMARY = QColor("#86EFAC")           # Smeraldo M3 (Listening)
MD3_PRIMARY_CONTAINER = QColor("#064E3B")
MD3_ON_PRIMARY_CONTAINER = QColor("#D1FAE5")

MD3_AMBER = QColor("#FDE68A")             # Ambra M3 (Processing)
MD3_AMBER_CONTAINER = QColor("#78350F")

MD3_SECONDARY = QColor("#93C5FD")         # Blu Professionale
MD3_SECONDARY_CONTAINER = QColor("#1E3A8A")

MD3_VIOLET = QColor("#C4B5FD")            # Viola Tecnico
MD3_VIOLET_CONTAINER = QColor("#4C1D95")

MD3_ERROR = QColor("#FCA5A5")             # Errore M3
MD3_ERROR_CONTAINER = QColor("#7F1D1D")

MD3_OUTLINE = QColor("#49454F")
MD3_OUTLINE_VARIANT = QColor("#36343B")

MD3_ON_SURFACE = QColor("#E6E0E9")
MD3_ON_SURFACE_VARIANT = QColor("#CAC4D0")

# Mappe Colori Preset M3
PRESET_M3_PALETTE = {
    "casual": {
        "text": MD3_PRIMARY,
        "container": MD3_PRIMARY_CONTAINER,
        "border": QColor(134, 239, 172, 100),
        "name": "CASUAL"
    },
    "professional": {
        "text": MD3_SECONDARY,
        "container": MD3_SECONDARY_CONTAINER,
        "border": QColor(147, 197, 253, 100),
        "name": "FORMALE"
    },
    "concise": {
        "text": MD3_AMBER,
        "container": MD3_AMBER_CONTAINER,
        "border": QColor(253, 230, 138, 100),
        "name": "SINTESI"
    },
    "technical": {
        "text": MD3_VIOLET,
        "container": MD3_VIOLET_CONTAINER,
        "border": QColor(196, 181, 253, 100),
        "name": "TECNICO"
    }
}

# Material 3 Expressive Dialog Stylesheet
MATERIAL3_STYLE = """
QDialog {
    background-color: #141218;
    color: #E6E0E9;
    font-family: 'Segoe UI Variable Display', 'Segoe UI', 'Roboto', sans-serif;
    font-size: 13px;
    border-radius: 28px;
}

QWidget {
    color: #E6E0E9;
    font-family: 'Segoe UI Variable Text', 'Segoe UI', 'Roboto', sans-serif;
}

/* Material 3 Tabs (Pill Navigation) */
QTabWidget::pane {
    border: none;
    background: transparent;
    top: 4px;
}

QTabBar {
    background: transparent;
    qproperty-drawBase: 0;
}

QTabBar::tab {
    background-color: #1D1B20;
    color: #CAC4D0;
    padding: 10px 20px;
    margin-right: 6px;
    border-radius: 20px;
    font-weight: 600;
    font-size: 12px;
    border: 1px solid #36343B;
}

QTabBar::tab:selected {
    background-color: #36343B;
    color: #86EFAC;
    border: 1px solid #86EFAC;
}

QTabBar::tab:hover:!selected {
    background-color: #2B2930;
    color: #E6E0E9;
}

/* Material 3 Surface Cards */
QGroupBox {
    background-color: #211F26;
    border: 1px solid #36343B;
    border-radius: 16px;
    margin-top: 24px;
    padding: 20px 16px 16px 16px;
    font-weight: 700;
    color: #86EFAC;
    font-size: 11px;
    letter-spacing: 0.8px;
    text-transform: uppercase;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 16px;
    padding: 0 8px;
    background-color: #211F26;
    border-radius: 4px;
}

/* Material 3 Outlined Input Fields */
QLineEdit, QComboBox, QSpinBox, QTextEdit {
    background-color: #1D1B20;
    border: 1px solid #49454F;
    border-radius: 12px;
    padding: 9px 14px;
    color: #E6E0E9;
    font-size: 13px;
    selection-background-color: #064E3B;
    selection-color: #D1FAE5;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus {
    border: 2px solid #86EFAC;
    background-color: #211F26;
}

QComboBox::drop-down {
    border: none;
    padding-right: 12px;
}

QComboBox QAbstractItemView {
    background-color: #2B2930;
    border: 1px solid #49454F;
    border-radius: 12px;
    selection-background-color: #36343B;
    selection-color: #86EFAC;
    color: #E6E0E9;
    padding: 6px;
}

/* Material 3 Buttons */
QPushButton {
    background-color: #2B2930;
    border: 1px solid #49454F;
    border-radius: 20px;
    padding: 9px 20px;
    color: #E6E0E9;
    font-weight: 600;
    font-size: 13px;
}

QPushButton:hover {
    background-color: #36343B;
    border-color: #CAC4D0;
}

QPushButton:pressed {
    background-color: #211F26;
}

/* Material 3 Filled Primary Button */
QPushButton#PrimaryButton {
    background-color: #86EFAC;
    color: #052E16;
    border: none;
    font-weight: 700;
}

QPushButton#PrimaryButton:hover {
    background-color: #A7F3D0;
}

QPushButton#PrimaryButton:pressed {
    background-color: #6EE7B7;
}

/* Material 3 Tonal Accent Button */
QPushButton#TonalButton {
    background-color: #064E3B;
    color: #D1FAE5;
    border: 1px solid #059669;
}

QPushButton#TonalButton:hover {
    background-color: #047857;
}

/* Material 3 Switches / Checkboxes */
QCheckBox {
    spacing: 12px;
    color: #E6E0E9;
    font-size: 13px;
    font-weight: 500;
}

QCheckBox::indicator {
    width: 22px;
    height: 22px;
    border-radius: 6px;
    border: 2px solid #49454F;
    background-color: #1D1B20;
}

QCheckBox::indicator:hover {
    border-color: #86EFAC;
}

QCheckBox::indicator:checked {
    background-color: #86EFAC;
    border-color: #86EFAC;
    image: none;
}

/* Material 3 Sliders */
QSlider::groove:horizontal {
    border: none;
    height: 6px;
    background: #36343B;
    border-radius: 3px;
}

QSlider::sub-page:horizontal {
    background: #86EFAC;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #86EFAC;
    border: 2px solid #064E3B;
    width: 18px;
    height: 18px;
    margin: -6px 0;
    border-radius: 9px;
}

QSlider::handle:horizontal:hover {
    background: #A7F3D0;
    transform: scale(1.1);
}

/* ScrollBar */
QScrollBar:vertical {
    background: transparent;
    width: 6px;
    margin: 4px;
}

QScrollBar::handle:vertical {
    background: #49454F;
    min-height: 24px;
    border-radius: 3px;
}

QScrollBar::handle:vertical:hover {
    background: #79747E;
}
"""
