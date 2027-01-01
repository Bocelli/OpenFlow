"""OpenFlow Desktop - pillola fluttuante (HUD).

Pillola trascinabile con aggancio ai bordi e memoria della posizione.
Si riduce a una icona circolare di 44 px; un clic sull'icona la riapre.
Estetica "banco di registrazione": grafite caldo, bordo sottile, spia ambra
e misuratore a 5 tacche. Nessun alone, nessun focus rubato (WS_EX_NOACTIVATE).
"""

import math
import random
import win32con
import win32gui
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF, QPoint, QRect
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath, QFont, QCursor
from PySide6.QtWidgets import QWidget, QApplication

from .theme import (
    SURFACE, SURFACE_HIGH, HAIRLINE, HAIRLINE_STRONG,
    TEXT, TEXT_SECONDARY, TEXT_MUTED,
    AMBER, RED, GREEN, PRESET_NAMES,
)

STATE_IDLE = "idle"
STATE_LISTENING = "listening"
STATE_PROCESSING = "processing"
STATE_SUCCESS = "success"
STATE_ERROR = "error"

PRESET_CYCLE = ["casual", "professional", "concise", "technical"]

# Dimensione dell'icona ridotta (minimizzata)
MINI_SIZE = 44


class FloatingIsland(QWidget):
    def __init__(self, config_manager, on_clicked=None):
        super().__init__()
        self.config = config_manager
        self.on_clicked = on_clicked

        self.current_state = STATE_IDLE
        self.status_text = f"OpenFlow · {self.config.get('hotkey', 'F8')}"
        self.active_preset = self.config.get("active_preset", "casual")

        # Dimensioni pillola
        self.base_width = 300
        self.base_height = 48
        self.corner_radius = 24.0

        # Modalita ridotta a icona (persistita in config)
        self.is_minimized = bool(self.config.get("pill_minimized", False))

        # Equalizzatore a 5 barre
        self.bars_count = 5
        self.target_amplitude = 0.0
        self.bar_heights = [5.0] * self.bars_count
        self.pulse_phase = 0.0

        # Gestione trascinamento e posizione
        self.is_dragging = False
        self.drag_moved = False
        self.drag_start_pos = QPoint()
        self.press_global_pos = QPoint()

        # Finestra Windows sempre in alto e senza attivazione
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool |
            Qt.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setCursor(QCursor(Qt.PointingHandCursor if self.is_minimized else Qt.OpenHandCursor))

        # Timer animazione (60 fps)
        self.anim_timer = QTimer(self)
        self.anim_timer.setInterval(16)
        self.anim_timer.timeout.connect(self._on_animation_frame)
        self.anim_timer.start()

        # Timer ripristino stato a riposo
        self.reset_timer = QTimer(self)
        self.reset_timer.setSingleShot(True)
        self.reset_timer.timeout.connect(self.set_idle)

        self.reposition()

    def showEvent(self, event):
        super().showEvent(event)
        self._apply_win32_no_activate()

    def _apply_win32_no_activate(self):
        """Impedisce alla pillola di rubare il focus alla finestra attiva."""
        try:
            hwnd = int(self.winId())
            ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
            ex_style |= (win32con.WS_EX_NOACTIVATE | win32con.WS_EX_TOOLWINDOW | win32con.WS_EX_TOPMOST)
            win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, ex_style)
        except Exception as e:
            print(f"[FloatingIsland] Win32 style info: {e}")

    # =========================================================================
    # POSIZIONE, AGGANCIO, PERSISTENZA
    # =========================================================================

    def _target_size(self):
        """Restituisce (larghezza, altezza) correnti in base allo stato ridotto o esteso."""
        if self.is_minimized:
            return MINI_SIZE, MINI_SIZE
        return self.base_width, self.base_height

    def _available_geometry(self) -> QRect:
        screen = self.screen() or (self.window().screen() if self.window() else None) or QApplication.primaryScreen()
        if screen is None:
            return QRect(0, 0, 1920, 1080)
        return screen.availableGeometry()

    def reposition(self):
        """Posiziona la pillola: coordinate salvate se presenti, altrimenti in alto o in basso."""
        geo = self._available_geometry()
        width, height = self._target_size()

        saved_x = self.config.get("pill_pos_x", None)
        saved_y = self.config.get("pill_pos_y", None)

        if saved_x is not None and saved_y is not None:
            clamped_x = max(geo.x(), min(geo.x() + geo.width() - width, int(saved_x)))
            clamped_y = max(geo.y(), min(geo.y() + geo.height() - height, int(saved_y)))
            self.setGeometry(clamped_x, clamped_y, width, height)
        else:
            pos_pref = self.config.get("island_position", "top")
            x = geo.x() + (geo.width() - width) // 2
            if pos_pref == "bottom":
                y = geo.y() + geo.height() - height - 28
            else:
                y = geo.y() + 22
            self.setGeometry(x, y, width, height)

    def reset_to_default_position(self, position: str = "top"):
        """Ripristina la pillola al centro in alto o in basso."""
        self.config.set("pill_pos_x", None)
        self.config.set("pill_pos_y", None)
        self.config.set("island_position", position)
        self.reposition()

    def set_minimized(self, minimized: bool, persist: bool = True):
        """Riduce la pillola a icona circolare o la riespande, mantenendo il centro."""
        minimized = bool(minimized)
        if minimized == self.is_minimized:
            return

        center = self.frameGeometry().center()
        self.is_minimized = minimized
        width, height = self._target_size()
        geo = self._available_geometry()

        x = center.x() - width // 2
        y = center.y() - height // 2
        x = max(geo.x(), min(geo.x() + geo.width() - width, x))
        y = max(geo.y(), min(geo.y() + geo.height() - height, y))
        self.setGeometry(x, y, width, height)
        self.setCursor(QCursor(Qt.PointingHandCursor if minimized else Qt.OpenHandCursor))

        if persist:
            self.config.set("pill_minimized", minimized)
        self.update()

    def toggle_minimized(self):
        self.set_minimized(not self.is_minimized)

    def _snap_and_save_position(self):
        """Aggancia la pillola ai bordi dello schermo (25 px) e salva la posizione."""
        geo = self._available_geometry()
        snap_dist = 25

        cur_x = self.x()
        cur_y = self.y()

        if abs(cur_x - geo.x()) < snap_dist:
            cur_x = geo.x() + 12
        elif abs(cur_x + self.width() - (geo.x() + geo.width())) < snap_dist:
            cur_x = geo.x() + geo.width() - self.width() - 12
        elif abs(cur_x + (self.width() // 2) - (geo.x() + geo.width() // 2)) < snap_dist:
            cur_x = geo.x() + (geo.width() - self.width()) // 2

        if abs(cur_y - geo.y()) < snap_dist:
            cur_y = geo.y() + 14
        elif abs(cur_y + self.height() - (geo.y() + geo.height())) < snap_dist:
            cur_y = geo.y() + geo.height() - self.height() - 14

        self.move(cur_x, cur_y)
        self.config.set("pill_pos_x", cur_x)
        self.config.set("pill_pos_y", cur_y)
        self.config.set("island_position", "custom")

    # =========================================================================
    # STATI
    # =========================================================================

    def set_listening(self):
        self.current_state = STATE_LISTENING
        self.status_text = "In ascolto"
        self.active_preset = self.config.get("active_preset", "casual")
        self.reset_timer.stop()
        self.show()
        self.update()

    def set_processing(self, provider_name: str = "Groq"):
        self.current_state = STATE_PROCESSING
        self.status_text = f"Riformulo con {provider_name}"
        self.reset_timer.stop()
        self.show()
        self.update()

    def set_success(self, message: str = "Incollato"):
        self.current_state = STATE_SUCCESS
        self.status_text = message
        self.update()
        delay = self.config.get("auto_hide_delay_ms", 1100)
        self.reset_timer.start(delay)

    def set_error(self, message: str = "Errore"):
        self.current_state = STATE_ERROR
        self.status_text = message[:26]
        self.update()
        self.reset_timer.start(2800)

    def set_idle(self):
        self.current_state = STATE_IDLE
        self.status_text = f"OpenFlow · {self.config.get('hotkey', 'F8')}"
        self.active_preset = self.config.get("active_preset", "casual")
        self.target_amplitude = 0.0
        self.update()

    def update_audio_amplitude(self, amp: float):
        self.target_amplitude = max(0.0, min(1.0, amp))

    # =========================================================================
    # ANIMAZIONE
    # =========================================================================

    def _on_animation_frame(self):
        self.pulse_phase = (self.pulse_phase + 0.10) % (math.pi * 2)

        if self.current_state == STATE_LISTENING:
            for i in range(self.bars_count):
                spread = math.sin((i / (self.bars_count - 1)) * math.pi)
                target_h = 5.0 + (self.target_amplitude * 22.0 * spread * random.uniform(0.75, 1.25))
                self.bar_heights[i] += (target_h - self.bar_heights[i]) * 0.38
            self.update()

        elif self.current_state == STATE_PROCESSING:
            self.update()

    # =========================================================================
    # DISEGNO
    # =========================================================================

    def _surface_color(self) -> QColor:
        opacity = self.config.get("island_opacity", 0.96)
        return QColor(SURFACE.red(), SURFACE.green(), SURFACE.blue(), int(255 * opacity))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.TextAntialiasing)

        if self.is_minimized:
            self._paint_minimized(painter)
            return

        rect = QRectF(1.5, 1.5, self.width() - 3.0, self.height() - 3.0)
        path = QPainterPath()
        path.addRoundedRect(rect, self.corner_radius, self.corner_radius)
        painter.fillPath(path, QBrush(self._surface_color()))

        # Bordo sottile, neutro. Solo lo stato "in ascolto" lo schiarisce un poco.
        border_col = HAIRLINE_STRONG if self.current_state == STATE_LISTENING else HAIRLINE
        painter.setPen(QPen(border_col, 1.0))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(rect, self.corner_radius, self.corner_radius)

        self._draw_drag_handle(painter)
        self._draw_state_indicator(painter)
        self._draw_center_content(painter)
        self._draw_preset_chip(painter)
        self._draw_minimize_button(painter)

    def _paint_minimized(self, painter: QPainter):
        """Icona circolare 44 px con stato animato."""
        width = self.width()
        height = self.height()
        rect = QRectF(1.5, 1.5, width - 3.0, height - 3.0)
        radius = rect.height() / 2.0
        cx = width / 2.0
        cy = height / 2.0

        path = QPainterPath()
        path.addRoundedRect(rect, radius, radius)
        painter.fillPath(path, QBrush(self._surface_color()))
        painter.setPen(QPen(HAIRLINE_STRONG if self.current_state == STATE_LISTENING else HAIRLINE, 1.2))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(rect, radius, radius)

        if self.current_state == STATE_LISTENING:
            heights = self.bar_heights[1:4] if len(self.bar_heights) >= 4 else self.bar_heights[:3]
            heights = [max(5.0, min(height * 0.40, bar_h)) for bar_h in heights]
            self._draw_meter_bars(painter, cx, cy, heights, bar_w=3.2, gap=3.0, color=TEXT)
            # Spia di registrazione
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(RED))
            painter.drawEllipse(QPointF(cx + 11.0, cy - 11.0), 2.6, 2.6)

        elif self.current_state == STATE_PROCESSING:
            painter.setPen(QPen(AMBER, 2.0, Qt.SolidLine, Qt.RoundCap))
            painter.setBrush(Qt.NoBrush)
            r = 7.5
            start_angle = int((self.pulse_phase * 180 / math.pi * 2.5) * 16)
            painter.drawArc(QRectF(cx - r, cy - r, 2 * r, 2 * r), start_angle, int(130 * 16))

        elif self.current_state == STATE_SUCCESS:
            self._draw_check(painter, cx, cy, GREEN, width=12.0)

        elif self.current_state == STATE_ERROR:
            painter.setPen(QPen(RED, 2.2, Qt.SolidLine, Qt.RoundCap))
            painter.drawLine(QPointF(cx, cy - 6.0), QPointF(cx, cy + 1.5))
            painter.drawEllipse(QPointF(cx, cy + 6.0), 1.1, 1.1)

        else:
            # Riposo: marchio a 3 tacche + spia ambra
            self._draw_meter_bars(painter, cx, cy - 2.0, [7.0, 12.0, 9.0], bar_w=3.2, gap=3.0, color=TEXT_SECONDARY)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(AMBER))
            painter.drawEllipse(QPointF(cx, cy + 10.5), 1.6, 1.6)

    def _draw_meter_bars(self, painter: QPainter, cx: float, cy: float, heights, bar_w: float, gap: float, color: QColor):
        total = len(heights) * bar_w + (len(heights) - 1) * gap
        start_x = cx - total / 2.0
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(color))
        for i, h in enumerate(heights):
            bx = start_x + i * (bar_w + gap)
            painter.drawRoundedRect(QRectF(bx, cy - h / 2.0, bar_w, h), 1.6, 1.6)

    def _draw_check(self, painter: QPainter, cx: float, cy: float, color: QColor, width: float = 12.0):
        painter.setPen(QPen(color, 2.1, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.setBrush(Qt.NoBrush)
        half = width / 2.0
        painter.drawLine(QPointF(cx - half + 1.0, cy), QPointF(cx - 1.0, cy + 4.0))
        painter.drawLine(QPointF(cx - 1.0, cy + 4.0), QPointF(cx + half, cy - 4.0))

    def _draw_drag_handle(self, painter: QPainter):
        """Maniglia a 6 punti per il trascinamento (sinistra)."""
        start_x = 13.0
        start_y = (self.height() / 2.0) - 6.0
        dot_r = 1.4
        spacing_x = 4.0
        spacing_y = 4.6

        color = QColor(TEXT_SECONDARY) if self.is_dragging else QColor(TEXT_MUTED)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(color))
        for col in range(2):
            for row in range(3):
                painter.drawEllipse(QPointF(start_x + col * spacing_x, start_y + row * spacing_y), dot_r, dot_r)

    def _draw_state_indicator(self, painter: QPainter):
        center_x = 36.0
        center_y = self.height() / 2.0

        if self.current_state == STATE_LISTENING:
            pulse = 3.4 + 0.4 * math.sin(self.pulse_phase)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(RED))
            painter.drawEllipse(QPointF(center_x, center_y), pulse, pulse)

        elif self.current_state == STATE_PROCESSING:
            r = 5.5
            start_angle = int((self.pulse_phase * 180 / math.pi * 2.5) * 16)
            painter.setPen(QPen(AMBER, 2.0, Qt.SolidLine, Qt.RoundCap))
            painter.setBrush(Qt.NoBrush)
            painter.drawArc(QRectF(center_x - r, center_y - r, 2 * r, 2 * r), start_angle, int(130 * 16))

        elif self.current_state == STATE_SUCCESS:
            self._draw_check(painter, center_x, center_y, GREEN, width=10.0)

        elif self.current_state == STATE_ERROR:
            painter.setPen(QPen(RED, 2.0, Qt.SolidLine, Qt.RoundCap))
            painter.drawLine(QPointF(center_x, center_y - 5.0), QPointF(center_x, center_y + 1.5))
            painter.drawEllipse(QPointF(center_x, center_y + 6.0), 1.1, 1.1)

        else:
            # Spia di stato a riposo
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(AMBER))
            painter.drawEllipse(QPointF(center_x, center_y), 2.2, 2.2)

    def _draw_center_content(self, painter: QPainter):
        center_y = self.height() / 2.0
        chip_left = self._get_preset_chip_rect().left()

        if self.current_state == STATE_LISTENING:
            start_x = 52.0
            bar_w = 3.2
            gap = 3.2
            heights = [max(5.0, h) for h in self.bar_heights]
            self._draw_meter_bars(painter, start_x + (self.bars_count * bar_w + (self.bars_count - 1) * gap) / 2.0,
                                  center_y, heights, bar_w, gap, TEXT)

            font = QFont("Segoe UI Variable Display", 10, QFont.DemiBold)
            painter.setFont(font)
            painter.setPen(TEXT_SECONDARY)
            text_x = start_x + (self.bars_count * bar_w + (self.bars_count - 1) * gap) + 10.0
            text_w = max(48.0, chip_left - text_x - 8.0)
            label = painter.fontMetrics().elidedText(self.status_text, Qt.ElideRight, int(text_w))
            painter.drawText(QRectF(text_x, 0, text_w, self.height()), Qt.AlignVCenter | Qt.AlignLeft, label)

        else:
            font = QFont("Segoe UI Variable Display", 10, QFont.DemiBold)
            painter.setFont(font)
            painter.setPen(TEXT if self.current_state != STATE_ERROR else TEXT)
            text_w = max(60.0, chip_left - 52.0 - 8.0)
            label = painter.fontMetrics().elidedText(self.status_text, Qt.ElideRight, int(text_w))
            painter.drawText(QRectF(52, 0, text_w, self.height()), Qt.AlignVCenter | Qt.AlignLeft, label)

    def _get_preset_chip_rect(self) -> QRectF:
        chip_w = 68.0
        chip_h = 24.0
        chip_x = self.width() - chip_w - 30.0
        chip_y = (self.height() - chip_h) / 2.0
        return QRectF(chip_x, chip_y, chip_w, chip_h)

    def _get_minimize_button_rect(self) -> QRectF:
        size = 20.0
        return QRectF(self.width() - size - 6.0, (self.height() - size) / 2.0, size, size)

    def _draw_preset_chip(self, painter: QPainter):
        """Chip sobrio con il nome dello stile attivo; un clic lo cambia."""
        preset_key = self.active_preset.lower()
        name = PRESET_NAMES.get(preset_key, PRESET_NAMES["casual"])
        chip_rect = self._get_preset_chip_rect()

        painter.setPen(QPen(HAIRLINE_STRONG, 1.0))
        painter.setBrush(QBrush(SURFACE_HIGH))
        painter.drawRoundedRect(chip_rect, 8.0, 8.0)

        font = QFont("Segoe UI Variable Display", 9, QFont.Medium)
        painter.setFont(font)
        painter.setPen(TEXT_SECONDARY)
        painter.drawText(chip_rect, Qt.AlignCenter, name)

    def _draw_minimize_button(self, painter: QPainter):
        """Pulsante circolare che riduce la pillola a icona."""
        rect = self._get_minimize_button_rect()
        painter.setPen(QPen(HAIRLINE_STRONG, 1.0))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(rect)

        line_w = 8.0
        cx = rect.center().x()
        cy = rect.center().y()
        painter.setPen(QPen(TEXT_SECONDARY, 1.6, Qt.SolidLine, Qt.RoundCap))
        painter.drawLine(QPointF(cx - line_w / 2.0, cy), QPointF(cx + line_w / 2.0, cy))

    # =========================================================================
    # EVENTI MOUSE
    # =========================================================================

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        pos = event.position()

        if not self.is_minimized:
            if self._get_minimize_button_rect().contains(pos):
                self.set_minimized(True)
                event.accept()
                return

            if self._get_preset_chip_rect().contains(pos):
                self._cycle_preset()
                event.accept()
                return

        self.is_dragging = True
        self.drag_moved = False
        self.press_global_pos = event.globalPosition().toPoint()
        self.drag_start_pos = self.press_global_pos - self.frameGeometry().topLeft()
        self.setCursor(QCursor(Qt.ClosedHandCursor))
        self.update()
        event.accept()

    def mouseMoveEvent(self, event):
        if self.is_dragging and (event.buttons() & Qt.LeftButton):
            global_pos = event.globalPosition().toPoint()
            if not self.drag_moved:
                if (global_pos - self.press_global_pos).manhattanLength() < 4:
                    event.accept()
                    return
                self.drag_moved = True
            new_pos = global_pos - self.drag_start_pos
            self.move(new_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.is_dragging:
            self.is_dragging = False
            if self.drag_moved:
                self._snap_and_save_position()
            elif self.is_minimized:
                self.set_minimized(False)
            self.setCursor(QCursor(Qt.PointingHandCursor if self.is_minimized else Qt.OpenHandCursor))
            self.update()
            event.accept()

    def mouseDoubleClickEvent(self, event):
        if self.is_minimized:
            self.set_minimized(False)
            event.accept()
            return
        if (not self._get_preset_chip_rect().contains(event.position())
                and not self._get_minimize_button_rect().contains(event.position())):
            if self.on_clicked:
                self.on_clicked()
        event.accept()

    def _cycle_preset(self):
        """Cicla tra i 4 stili (Naturale -> Formale -> Sintesi -> Tecnico)."""
        cur_idx = PRESET_CYCLE.index(self.active_preset.lower()) if self.active_preset.lower() in PRESET_CYCLE else 0
        next_preset = PRESET_CYCLE[(cur_idx + 1) % len(PRESET_CYCLE)]
        self.active_preset = next_preset
        self.config.set("active_preset", next_preset)
        self.update()
