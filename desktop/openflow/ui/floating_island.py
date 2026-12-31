"""OpenFlow PC - Material 3 Expressive Floating Island HUD
Pillola fluttuante trascinabile con aggancio ai bordi e memorizzazione della posizione.
Puo essere ridotta a una semplice icona circolare (minimizzata) con un clic.
Estetica Material 3 con tonal container, maniglia tattile a 6 punti, equalizzatore a capsule
e chip interattivo per cambiare stile al volo. Zero furto di focus (WS_EX_NOACTIVATE).
"""

import math
import random
import win32con
import win32gui
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF, QPoint, QRect
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath, QFont, QCursor
from PySide6.QtWidgets import QWidget, QApplication

from .theme import (
    MD3_SURFACE_CONTAINER_LOW, MD3_SURFACE_CONTAINER_HIGH,
    MD3_PRIMARY, MD3_PRIMARY_CONTAINER, MD3_ON_PRIMARY_CONTAINER,
    MD3_AMBER, MD3_AMBER_CONTAINER, MD3_ERROR,
    MD3_OUTLINE, MD3_OUTLINE_VARIANT, MD3_ON_SURFACE, MD3_ON_SURFACE_VARIANT,
    PRESET_M3_PALETTE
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
        self.status_text = f"OpenFlow • {self.config.get('hotkey', 'F8')}"
        self.active_preset = self.config.get("active_preset", "casual")

        # Dimensioni Material 3 Pill
        self.base_width = 300
        self.base_height = 48
        self.corner_radius = 24.0

        # Modalita ridotta a icona (persistita in config)
        self.is_minimized = bool(self.config.get("pill_minimized", False))

        # Equalizzatore Audio a Capsule (5 barre)
        self.bars_count = 5
        self.target_amplitude = 0.0
        self.bar_heights = [5.0] * self.bars_count
        self.pulse_phase = 0.0

        # Gestione Trascinamento & Posizione
        self.is_dragging = False
        self.drag_moved = False
        self.drag_start_pos = QPoint()
        self.press_global_pos = QPoint()

        # Configurazione Finestra Windows Topmost & Non-Activating
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool |
            Qt.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setCursor(QCursor(Qt.PointingHandCursor if self.is_minimized else Qt.OpenHandCursor))

        # Timer Animazione Forma d'Onda (60 FPS)
        self.anim_timer = QTimer(self)
        self.anim_timer.setInterval(16)
        self.anim_timer.timeout.connect(self._on_animation_frame)
        self.anim_timer.start()

        # Timer Ripristino IDLE
        self.reset_timer = QTimer(self)
        self.reset_timer.setSingleShot(True)
        self.reset_timer.timeout.connect(self.set_idle)

        self.reposition()

    def showEvent(self, event):
        super().showEvent(event)
        self._apply_win32_no_activate()

    def _apply_win32_no_activate(self):
        """Imposta lo stile esteso Win32 per impedire il furto del cursore e del focus."""
        try:
            hwnd = int(self.winId())
            ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
            ex_style |= (win32con.WS_EX_NOACTIVATE | win32con.WS_EX_TOOLWINDOW | win32con.WS_EX_TOPMOST)
            win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, ex_style)
        except Exception as e:
            print(f"[FloatingIsland] Win32 style info: {e}")

    # =========================================================================
    # GESTIONE POSIZIONAMENTO, AGGANCIO E PERSISTENZA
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
        """Posiziona la pillola: se l'utente l'ha trascinata, ripristina le coordinate esatte."""
        geo = self._available_geometry()
        width, height = self._target_size()

        saved_x = self.config.get("pill_pos_x", None)
        saved_y = self.config.get("pill_pos_y", None)

        if saved_x is not None and saved_y is not None:
            # Verifica che le coordinate salvate siano ancora all'interno dello schermo
            clamped_x = max(geo.x(), min(geo.x() + geo.width() - width, int(saved_x)))
            clamped_y = max(geo.y(), min(geo.y() + geo.height() - height, int(saved_y)))
            self.setGeometry(clamped_x, clamped_y, width, height)
        else:
            # Posizionamento predefinito
            pos_pref = self.config.get("island_position", "top")
            x = geo.x() + (geo.width() - width) // 2
            if pos_pref == "bottom":
                y = geo.y() + geo.height() - height - 28
            else:
                y = geo.y() + 22
            self.setGeometry(x, y, width, height)

    def reset_to_default_position(self, position: str = "top"):
        """Ripristina la pillola al centro dello schermo in alto o in basso."""
        self.config.set("pill_pos_x", None)
        self.config.set("pill_pos_y", None)
        self.config.set("island_position", position)
        self.reposition()

    def set_minimized(self, minimized: bool, persist: bool = True):
        """Riduce la pillola a una semplice icona circolare o la riespande mantenendo il centro."""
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
        """Applica l'aggancio magnetico ai bordi dello schermo (25px) e salva la posizione."""
        geo = self._available_geometry()
        snap_dist = 25

        cur_x = self.x()
        cur_y = self.y()

        # Aggancio magnetico orizzontale
        if abs(cur_x - geo.x()) < snap_dist:
            cur_x = geo.x() + 12
        elif abs(cur_x + self.width() - (geo.x() + geo.width())) < snap_dist:
            cur_x = geo.x() + geo.width() - self.width() - 12
        elif abs(cur_x + (self.width() // 2) - (geo.x() + geo.width() // 2)) < snap_dist:
            cur_x = geo.x() + (geo.width() - self.width()) // 2

        # Aggancio magnetico verticale
        if abs(cur_y - geo.y()) < snap_dist:
            cur_y = geo.y() + 14
        elif abs(cur_y + self.height() - (geo.y() + geo.height())) < snap_dist:
            cur_y = geo.y() + geo.height() - self.height() - 14

        self.move(cur_x, cur_y)
        self.config.set("pill_pos_x", cur_x)
        self.config.set("pill_pos_y", cur_y)
        self.config.set("island_position", "custom")

    # =========================================================================
    # STATI APPLICATIVI
    # =========================================================================

    def set_listening(self):
        self.current_state = STATE_LISTENING
        self.status_text = "In ascolto..."
        self.active_preset = self.config.get("active_preset", "casual")
        self.reset_timer.stop()
        self.show()
        self.update()

    def set_processing(self, provider_name: str = "Groq"):
        self.current_state = STATE_PROCESSING
        self.status_text = f"Riformattazione {provider_name}..."
        self.reset_timer.stop()
        self.show()
        self.update()

    def set_success(self, message: str = "Incollato!"):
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
        self.status_text = f"OpenFlow • {self.config.get('hotkey', 'F8')}"
        self.active_preset = self.config.get("active_preset", "casual")
        self.target_amplitude = 0.0
        self.update()

    def update_audio_amplitude(self, amp: float):
        self.target_amplitude = max(0.0, min(1.0, amp))

    # =========================================================================
    # ANIMAZIONE FRAME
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
    # PAINT EVENT (MATERIAL 3 EXPRESSIVE RENDERING)
    # =========================================================================

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.TextAntialiasing)

        if self.is_minimized:
            self._paint_minimized(painter)
            return

        rect = QRectF(1.5, 1.5, self.width() - 3.0, self.height() - 3.0)

        # 1. Tracciato Pillola Material 3
        path = QPainterPath()
        path.addRoundedRect(rect, self.corner_radius, self.corner_radius)

        # 2. Riempimento Surface Container
        surface_color = QColor(29, 27, 32, int(255 * self.config.get("island_opacity", 0.96)))
        painter.fillPath(path, QBrush(surface_color))

        # 3. Bordo Attivo Material 3
        if self.current_state == STATE_LISTENING:
            # Glow emerald
            glow_pen = QPen(QColor(134, 239, 172, 80), 3.0)
            painter.setPen(glow_pen)
            painter.drawRoundedRect(rect, self.corner_radius, self.corner_radius)
            border_pen = QPen(MD3_PRIMARY, 1.4)
        elif self.current_state == STATE_PROCESSING:
            # Glow amber
            glow_pen = QPen(QColor(253, 230, 138, 80), 3.0)
            painter.setPen(glow_pen)
            painter.drawRoundedRect(rect, self.corner_radius, self.corner_radius)
            border_pen = QPen(MD3_AMBER, 1.4)
        elif self.current_state == STATE_ERROR:
            border_pen = QPen(MD3_ERROR, 1.4)
        elif self.current_state == STATE_SUCCESS:
            border_pen = QPen(MD3_PRIMARY, 1.4)
        else:
            border_pen = QPen(MD3_OUTLINE_VARIANT, 1.0)

        painter.setPen(border_pen)
        painter.drawRoundedRect(rect, self.corner_radius, self.corner_radius)

        # 4. Maniglia Tattile di Trascinamento a 6 punti (Sinistra)
        self._draw_drag_handle(painter)

        # 5. Indicatore di Stato
        self._draw_state_indicator(painter)

        # 6. Contenuto Centrale (Forma d'Onda a Capsule o Testo)
        self._draw_center_content(painter)

        # 7. Material 3 Preset Filter Chip (Destra, Cliccabile)
        self._draw_preset_chip(painter)

        # 8. Pulsante Riduci a Icona (Estrema Destra)
        self._draw_minimize_button(painter)

    def _paint_minimized(self, painter: QPainter):
        """Rendering compatto: icona circolare con indicatore di stato animato."""
        width = self.width()
        height = self.height()
        rect = QRectF(1.5, 1.5, width - 3.0, height - 3.0)
        radius = rect.height() / 2.0

        path = QPainterPath()
        path.addRoundedRect(rect, radius, radius)
        surface_color = QColor(29, 27, 32, int(255 * self.config.get("island_opacity", 0.96)))
        painter.fillPath(path, QBrush(surface_color))

        if self.current_state == STATE_LISTENING:
            glow_alpha = int(60 + 50 * (0.5 + 0.5 * math.sin(self.pulse_phase)))
            painter.setPen(QPen(QColor(134, 239, 172, glow_alpha), 3.4))
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(rect, radius, radius)
            border_pen = QPen(MD3_PRIMARY, 1.6)
        elif self.current_state == STATE_PROCESSING:
            border_pen = QPen(MD3_AMBER, 1.6)
        elif self.current_state == STATE_ERROR:
            border_pen = QPen(MD3_ERROR, 1.6)
        elif self.current_state == STATE_SUCCESS:
            border_pen = QPen(MD3_PRIMARY, 1.6)
        else:
            palette = PRESET_M3_PALETTE.get(self.active_preset.lower(), PRESET_M3_PALETTE["casual"])
            border_pen = QPen(palette["border"], 1.4)

        painter.setPen(border_pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(rect, radius, radius)

        cx = width / 2.0
        cy = height / 2.0

        if self.current_state == STATE_LISTENING:
            # Mini equalizzatore a 3 barre (le 3 centrali delle 5)
            bar_w = 3.2
            gap = 3.2
            heights = self.bar_heights[1:4] if len(self.bar_heights) >= 4 else self.bar_heights[:3]
            heights = [max(5.0, min(height * 0.42, bar_h)) for bar_h in heights]
            start_x = cx - (3 * bar_w + 2 * gap) / 2.0
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(MD3_PRIMARY))
            for i, bar_h in enumerate(heights):
                bx = start_x + i * (bar_w + gap)
                painter.drawRoundedRect(QRectF(bx, cy - bar_h / 2.0, bar_w, bar_h), 1.6, 1.6)

        elif self.current_state == STATE_PROCESSING:
            # Arco rotante ambra
            painter.setPen(QPen(MD3_AMBER, 2.2, Qt.SolidLine, Qt.RoundCap))
            painter.setBrush(Qt.NoBrush)
            r = 8.0
            start_angle = int((self.pulse_phase * 180 / math.pi * 2.5) * 16)
            painter.drawArc(QRectF(cx - r, cy - r, 2 * r, 2 * r), start_angle, int(140 * 16))

        elif self.current_state == STATE_SUCCESS:
            painter.setPen(QPen(MD3_PRIMARY, 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawLine(QPointF(cx - 5.5, cy), QPointF(cx - 1.5, cy + 4.5))
            painter.drawLine(QPointF(cx - 1.5, cy + 4.5), QPointF(cx + 6.5, cy - 4.5))

        elif self.current_state == STATE_ERROR:
            painter.setPen(QPen(MD3_ERROR, 2.2, Qt.SolidLine, Qt.RoundCap))
            painter.drawLine(QPointF(cx, cy - 5.5), QPointF(cx, cy + 2.0))
            painter.drawPoint(QPointF(cx, cy + 6.5))

        else:
            # Idle: glifo acustico a 3 barre nel colore del preset attivo
            palette = PRESET_M3_PALETTE.get(self.active_preset.lower(), PRESET_M3_PALETTE["casual"])
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(palette["text"]))
            bar_w = 3.4
            gap = 3.4
            factors = [0.55, 1.0, 0.75]
            start_x = cx - (3 * bar_w + 2 * gap) / 2.0
            for i, factor in enumerate(factors):
                bar_h = 14.0 * factor
                bx = start_x + i * (bar_w + gap)
                painter.drawRoundedRect(QRectF(bx, cy - bar_h / 2.0, bar_w, bar_h), 1.7, 1.7)

    def _draw_drag_handle(self, painter: QPainter):
        """Disegna la maniglia di trascinamento tattile a 6 punti (⋮⋮) tipica di Material 3."""
        start_x = 12.0
        start_y = (self.height() / 2.0) - 7.0
        dot_r = 1.6
        spacing_x = 4.5
        spacing_y = 5.0

        painter.setPen(Qt.NoPen)
        grip_color = QColor(147, 143, 153, 160) if not self.is_dragging else MD3_PRIMARY
        painter.setBrush(QBrush(grip_color))

        for col in range(2):
            for row in range(3):
                x = start_x + (col * spacing_x)
                y = start_y + (row * spacing_y)
                painter.drawEllipse(QPointF(x, y), dot_r, dot_r)

    def _draw_state_indicator(self, painter: QPainter):
        center_x = 34.0
        center_y = self.height() / 2.0

        if self.current_state == STATE_LISTENING:
            # Cerchio pulsante con onda morbida
            pulse = 1.0 + 0.22 * math.sin(self.pulse_phase)
            r = 5.0 * pulse
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(MD3_PRIMARY))
            painter.drawEllipse(QPointF(center_x, center_y), r, r)

        elif self.current_state == STATE_PROCESSING:
            # Segmento rotante Material 3 Expressive
            painter.setPen(QPen(MD3_AMBER, 2.2, Qt.SolidLine, Qt.RoundCap))
            painter.setBrush(Qt.NoBrush)
            span_angle = int(140 * 16)
            start_angle = int((self.pulse_phase * 180 / math.pi * 2.5) * 16)
            painter.drawArc(QRectF(center_x - 7, center_y - 7, 14, 14), start_angle, span_angle)

        elif self.current_state == STATE_SUCCESS:
            painter.setPen(QPen(MD3_PRIMARY, 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawLine(int(center_x - 5), int(center_y), int(center_x - 1), int(center_y + 4))
            painter.drawLine(int(center_x - 1), int(center_y + 4), int(center_x + 6), int(center_y - 4))

        elif self.current_state == STATE_ERROR:
            painter.setPen(QPen(MD3_ERROR, 2.2, Qt.SolidLine, Qt.RoundCap))
            painter.drawLine(int(center_x), int(center_y - 5), int(center_x), int(center_y + 2))
            painter.drawPoint(int(center_x), int(center_y + 6))

        else:
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(QColor(121, 116, 126)))
            painter.drawEllipse(QPointF(center_x, center_y), 4.0, 4.0)

    def _draw_center_content(self, painter: QPainter):
        center_y = self.height() / 2.0
        chip_left = self._get_preset_chip_rect().left()

        if self.current_state == STATE_LISTENING:
            start_x = 54.0
            bar_w = 4.0
            gap = 4.5

            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(MD3_PRIMARY))

            for i in range(self.bars_count):
                h = max(5.0, self.bar_heights[i])
                bx = start_x + (i * (bar_w + gap))
                by = center_y - (h / 2.0)
                painter.drawRoundedRect(QRectF(bx, by, bar_w, h), 2.0, 2.0)

            # Testo Material 3
            font = QFont("Segoe UI Variable Display", 10, QFont.Bold)
            painter.setFont(font)
            painter.setPen(MD3_ON_SURFACE)
            text_x = start_x + (self.bars_count * (bar_w + gap)) + 8
            text_w = max(48.0, chip_left - text_x - 8.0)
            text_rect = QRectF(text_x, 0, text_w, self.height())
            label = painter.fontMetrics().elidedText("In ascolto...", Qt.ElideRight, int(text_w))
            painter.drawText(text_rect, Qt.AlignVCenter | Qt.AlignLeft, label)

        else:
            font = QFont("Segoe UI Variable Display", 10, QFont.DemiBold)
            painter.setFont(font)
            painter.setPen(MD3_ON_SURFACE)
            text_w = max(60.0, chip_left - 52.0 - 8.0)
            text_rect = QRectF(52, 0, text_w, self.height())
            label = painter.fontMetrics().elidedText(self.status_text, Qt.ElideRight, int(text_w))
            painter.drawText(text_rect, Qt.AlignVCenter | Qt.AlignLeft, label)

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
        """Disegna il chip Material 3 con container tonal e testo contrastato."""
        preset_key = self.active_preset.lower()
        palette = PRESET_M3_PALETTE.get(preset_key, PRESET_M3_PALETTE["casual"])

        chip_rect = self._get_preset_chip_rect()

        # Sfondo Container M3
        painter.setPen(QPen(palette["border"], 1.0))
        painter.setBrush(QBrush(palette["container"]))
        painter.drawRoundedRect(chip_rect, 12.0, 12.0)

        # Testo del Chip
        font = QFont("Segoe UI Variable Display", 8, QFont.Bold)
        painter.setFont(font)
        painter.setPen(palette["text"])
        painter.drawText(chip_rect, Qt.AlignCenter, palette["name"])

    def _draw_minimize_button(self, painter: QPainter):
        """Disegna il pulsante circolare per ridurre la pillola a icona."""
        rect = self._get_minimize_button_rect()
        painter.setPen(QPen(QColor(73, 69, 79, 200), 1.0))
        painter.setBrush(QBrush(QColor(43, 41, 48, 210)))
        painter.drawEllipse(rect)

        line_w = 8.0
        cx = rect.center().x()
        cy = rect.center().y()
        painter.setPen(QPen(MD3_ON_SURFACE_VARIANT, 1.8, Qt.SolidLine, Qt.RoundCap))
        painter.drawLine(QPointF(cx - line_w / 2.0, cy), QPointF(cx + line_w / 2.0, cy))

    # =========================================================================
    # EVENTI MOUSE (DRAG & DROP, EDGE SNAPPING, PRESET CYCLE, MINIMIZE)
    # =========================================================================

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        pos = event.position()

        if not self.is_minimized:
            # Clic sul pulsante riduci a icona
            if self._get_minimize_button_rect().contains(pos):
                self.set_minimized(True)
                event.accept()
                return

            # Clic sul chip preset: cicla lo stile istantaneamente!
            if self._get_preset_chip_rect().contains(pos):
                self._cycle_preset()
                event.accept()
                return

        # Avvio trascinamento fluido (distingue clic breve da trascinamento)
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
                # Clic breve sull'icona ridotta: riespande la pillola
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
        """Cicla tra i 4 preset (Casual -> Formale -> Sintesi -> Tecnico) con un tocco."""
        cur_idx = PRESET_CYCLE.index(self.active_preset.lower()) if self.active_preset.lower() in PRESET_CYCLE else 0
        next_preset = PRESET_CYCLE[(cur_idx + 1) % len(PRESET_CYCLE)]
        self.active_preset = next_preset
        self.config.set("active_preset", next_preset)
        self.update()
