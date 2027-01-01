"""OpenFlow Desktop - finestra delle impostazioni.

Sezioni: Motore, Pillola, Audio, Tasti, Stili.
"""

import winreg
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QCheckBox, QTabWidget, QWidget,
    QGroupBox, QSlider, QProgressBar, QTextEdit, QMessageBox
)

from ..audio_recorder import AudioRecorder
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap

from .theme import build_stylesheet, AMBER, ON_AMBER, RED, SURFACE, TEXT, TEXT_SECONDARY, TEXT_MUTED


def _message_pixmap(kind: str) -> QPixmap:
    """Icona 32x32 per i riquadri di messaggio: cerchio ambra (info/avviso) o rosso (errore)."""
    pix = QPixmap(32, 32)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    color = RED if kind == "error" else AMBER
    if kind == "info":
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(AMBER))
        p.drawEllipse(QRectF(3, 3, 26, 26))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(ON_AMBER))
        p.drawEllipse(QPointF(16, 10.5), 1.9, 1.9)
        p.setPen(QPen(QColor(ON_AMBER), 2.8, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(16, 15), QPointF(16, 23))
    else:
        p.setPen(QPen(QColor(color), 2.0))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QRectF(3, 3, 26, 26))
        p.setPen(QPen(QColor(color), 2.6, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(16, 9.5), QPointF(16, 17.5))
        p.drawEllipse(QPointF(16, 22.5), 1.6, 1.6)
    p.end()
    return pix


def show_message(parent, kind: str, title: str, text: str):
    """Sostituisce QMessageBox.information/critical/warning con icona e stile coerenti."""
    box = QMessageBox(parent)
    box.setWindowTitle(title)
    box.setText(text)
    box.setIconPixmap(_message_pixmap(kind))
    box.setStandardButtons(QMessageBox.Ok)
    box.setStyleSheet(build_stylesheet())
    box.exec()


class SettingsDialog(QDialog):
    def __init__(self, config_manager, ai_client=None, floating_island=None, parent=None):
        super().__init__(parent)
        self.config = config_manager
        self.ai_client = ai_client
        self.island = floating_island

        self.setWindowTitle("OpenFlow - Impostazioni")
        self.resize(600, 660)
        self.setStyleSheet(build_stylesheet())

        self.test_recorder = None

        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(12)

        # Header Material 3
        header_layout = QHBoxLayout()
        header_text_layout = QVBoxLayout()
        header_text_layout.setSpacing(4)

        title_label = QLabel("OpenFlow")
        font_title = QFont("Segoe UI Variable Display", 20, QFont.DemiBold)
        title_label.setFont(font_title)
        title_label.setStyleSheet("color: #F2EFE9;")

        sub_label = QLabel("Dettatura vocale")
        sub_label.setStyleSheet("color: #A9A39B; font-size: 12px;")

        header_text_layout.addWidget(title_label)
        header_text_layout.addWidget(sub_label)
        header_layout.addLayout(header_text_layout)

        header_layout.addStretch()

        badge_label = QLabel("v1.1.0")
        badge_label.setStyleSheet("color: #726D66; font-size: 11px;")
        header_layout.addWidget(badge_label)
        main_layout.addLayout(header_layout)

        # Tabs Material 3
        self.tabs = QTabWidget()
        self.tabs.setUsesScrollButtons(False)
        self.tabs.addTab(self._create_api_tab(), "Motore")
        self.tabs.addTab(self._create_position_tab(), "Pillola")
        self.tabs.addTab(self._create_audio_tab(), "Audio")
        self.tabs.addTab(self._create_hotkey_tab(), "Tasti")
        self.tabs.addTab(self._create_presets_tab(), "Stili")
        main_layout.addWidget(self.tabs)

        # Barra Azioni Inferiore
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        btn_layout.addStretch()

        self.btn_cancel = QPushButton("Annulla")
        self.btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_cancel)

        self.btn_save = QPushButton("Salva")
        self.btn_save.setObjectName("PrimaryButton")
        self.btn_save.clicked.connect(self._save_and_close)
        btn_layout.addWidget(self.btn_save)

        main_layout.addLayout(btn_layout)

    # =========================================================================
    # TAB 1: MOTORE IA & CHIAVI (CON TEST VERIFICA IN TEMPO REALE)
    # =========================================================================

    def _create_api_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)

        group_provider = QGroupBox("Motore e modello")
        prov_layout = QVBoxLayout(group_provider)
        prov_layout.setSpacing(10)

        self.combo_provider = QComboBox()
        self.combo_provider.addItem("Groq (Whisper Turbo, modello automatico)", "groq")
        self.combo_provider.addItem("Google Gemini (Flash)", "gemini")
        self.combo_provider.addItem("OpenAI (Whisper-1 + GPT-4o-mini)", "openai")

        current_prov = self.config.get("active_provider", "groq")
        idx = self.combo_provider.findData(current_prov)
        if idx >= 0:
            self.combo_provider.setCurrentIndex(idx)
        prov_layout.addWidget(self.combo_provider)

        info_lbl = QLabel("Groq sceglie da solo il modello migliore del tuo account.")
        info_lbl.setStyleSheet("color: #A9A39B; font-size: 12px;")
        info_lbl.setWordWrap(True)
        prov_layout.addWidget(info_lbl)
        layout.addWidget(group_provider)

        group_keys = QGroupBox("Chiavi API")
        keys_layout = QVBoxLayout(group_keys)
        keys_layout.setSpacing(10)

        # Groq Key
        keys_layout.addWidget(QLabel("Chiave Groq (console.groq.com)"))
        self.input_groq_key = QLineEdit()
        self.input_groq_key.setEchoMode(QLineEdit.Password)
        self.input_groq_key.setText(self.config.get("groq_api_key", ""))
        self.input_groq_key.setPlaceholderText("gsk_...")
        keys_layout.addWidget(self.input_groq_key)

        # Gemini Key
        keys_layout.addWidget(QLabel("Chiave Gemini (aistudio.google.com)"))
        self.input_gemini_key = QLineEdit()
        self.input_gemini_key.setEchoMode(QLineEdit.Password)
        self.input_gemini_key.setText(self.config.get("gemini_api_key", ""))
        self.input_gemini_key.setPlaceholderText("AIzaSy...")
        keys_layout.addWidget(self.input_gemini_key)

        # OpenAI Key
        keys_layout.addWidget(QLabel("Chiave OpenAI (platform.openai.com)"))
        self.input_openai_key = QLineEdit()
        self.input_openai_key.setEchoMode(QLineEdit.Password)
        self.input_openai_key.setText(self.config.get("openai_api_key", ""))
        self.input_openai_key.setPlaceholderText("sk-proj-...")
        keys_layout.addWidget(self.input_openai_key)

        btn_row = QHBoxLayout()
        self.chk_show_keys = QCheckBox("Mostra chiavi in chiaro")
        self.chk_show_keys.toggled.connect(self._toggle_keys_visibility)
        btn_row.addWidget(self.chk_show_keys)
        btn_row.addStretch()

        self.btn_test_api = QPushButton("Verifica connessione")
        self.btn_test_api.setObjectName("TonalButton")
        self.btn_test_api.clicked.connect(self._test_api_connection)
        btn_row.addWidget(self.btn_test_api)

        keys_layout.addLayout(btn_row)
        layout.addWidget(group_keys)
        layout.addStretch()
        return widget

    def _toggle_keys_visibility(self, visible: bool):
        mode = QLineEdit.Normal if visible else QLineEdit.Password
        self.input_groq_key.setEchoMode(mode)
        self.input_gemini_key.setEchoMode(mode)
        self.input_openai_key.setEchoMode(mode)

    def _test_api_connection(self):
        prov = self.combo_provider.currentData()
        self.btn_test_api.setText("Verifica in corso...")
        self.btn_test_api.setEnabled(False)

        # Salvataggio temporaneo per test
        self.config.set("groq_api_key", self.input_groq_key.text().strip())
        self.config.set("gemini_api_key", self.input_gemini_key.text().strip())
        self.config.set("openai_api_key", self.input_openai_key.text().strip())

        try:
            if prov == "groq":
                key = self.input_groq_key.text().strip()
                if not key:
                    raise Exception("Inserisci prima la chiave API Groq.")
                models = self.ai_client._discover_best_groq_model(key)
                best_model = models[0] if models else "sconosciuto"
                res, err = self.ai_client._polish_groq("prova di test", "Rispondi OK")
                if err:
                    raise Exception(err)
                show_message(self, "info", "Groq", f"Groq risponde. Modello usato: {best_model}")
            elif prov == "gemini":
                res, err = self.ai_client._polish_gemini("test", "Rispondi OK")
                if err:
                    raise Exception(err)
                show_message(self, "info", "Gemini", "Gemini risponde.")
            elif prov == "openai":
                res, err = self.ai_client._polish_openai("test", "Rispondi OK")
                if err:
                    raise Exception(err)
                show_message(self, "info", "OpenAI", "OpenAI risponde.")
        except Exception as e:
            show_message(self, "error", "Connessione non riuscita", f"Impossibile connettersi al provider:\n{e}")
        finally:
            self.btn_test_api.setText("Verifica connessione")
            self.btn_test_api.setEnabled(True)

    # =========================================================================
    # TAB 2: PILLOLA & POSIZIONE (DRAGGABLE & SNAP)
    # =========================================================================

    def _create_position_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)

        group_drag = QGroupBox("Posizione e movimento")
        drag_layout = QVBoxLayout(group_drag)
        drag_layout.setSpacing(12)

        desc = QLabel(
            "Trascina la pillola tenendola premuta. La posizione resta salvata e si aggancia ai bordi.\n"
            "Con il pulsante – la pillola si riduce a icona: un clic la riapre."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #A9A39B; font-size: 12px;")
        drag_layout.addWidget(desc)

        self.chk_minimized = QCheckBox("Avvia la pillola come icona ridotta")
        self.chk_minimized.setChecked(bool(self.config.get("pill_minimized", False)))
        drag_layout.addWidget(self.chk_minimized)

        btn_row = QHBoxLayout()
        self.btn_reset_pos = QPushButton("Riporta la pillola in alto al centro")
        self.btn_reset_pos.setObjectName("TonalButton")
        self.btn_reset_pos.clicked.connect(self._reset_pill_position)
        btn_row.addWidget(self.btn_reset_pos)
        btn_row.addStretch()
        drag_layout.addLayout(btn_row)

        layout.addWidget(group_drag)

        group_look = QGroupBox("Aspetto")
        look_layout = QVBoxLayout(group_look)

        look_layout.addWidget(QLabel("Opacità della pillola"))
        self.slider_opacity = QSlider(Qt.Horizontal)
        self.slider_opacity.setRange(70, 100)
        self.slider_opacity.setValue(int(self.config.get("island_opacity", 0.96) * 100))
        look_layout.addWidget(self.slider_opacity)

        layout.addWidget(group_look)
        layout.addStretch()
        return widget

    def _reset_pill_position(self):
        self.config.set("pill_pos_x", None)
        self.config.set("pill_pos_y", None)
        self.config.set("island_position", "top")
        if self.island:
            self.island.reset_to_default_position("top")
        show_message(self, "info", "Posizione ripristinata", "La pillola è tornata in alto al centro.")

    # =========================================================================
    # TAB 3: AUDIO & MICROFONO
    # =========================================================================

    def _create_audio_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)

        group_device = QGroupBox("Microfono")
        dev_layout = QVBoxLayout(group_device)

        self.combo_devices = QComboBox()
        devices = AudioRecorder.get_input_devices()
        self.combo_devices.addItem("Predefinito di sistema", None)
        saved_device = self.config.get("input_device_index", None)

        selected_idx = 0
        for i, (idx, name, is_def) in enumerate(devices):
            self.combo_devices.addItem(name, idx)
            if saved_device == idx:
                selected_idx = i + 1

        self.combo_devices.setCurrentIndex(selected_idx)
        dev_layout.addWidget(self.combo_devices)

        test_row = QHBoxLayout()
        self.btn_test_mic = QPushButton("Prova microfono")
        self.btn_test_mic.clicked.connect(self._toggle_mic_test)
        test_row.addWidget(self.btn_test_mic)

        self.mic_level_bar = QProgressBar()
        self.mic_level_bar.setRange(0, 100)
        self.mic_level_bar.setValue(0)
        self.mic_level_bar.setTextVisible(False)
        self.mic_level_bar.setFixedHeight(10)
        self.mic_level_bar.setStyleSheet("""
            QProgressBar {
                background-color: #151413;
                border: 1px solid #2C2A27;
                border-radius: 4px;
            }
            QProgressBar::chunk {
                background-color: #E8A45C;
                border-radius: 3px;
            }
        """)
        test_row.addWidget(self.mic_level_bar)
        dev_layout.addLayout(test_row)
        layout.addWidget(group_device)

        group_vad = QGroupBox("Silenzio e suoni")
        vad_layout = QVBoxLayout(group_vad)

        vad_layout.addWidget(QLabel("Soglia del silenzio"))
        self.slider_vad = QSlider(Qt.Horizontal)
        self.slider_vad.setRange(5, 45)
        current_vad = int(self.config.get("silence_threshold_rms", 0.012) * 1000)
        self.slider_vad.setValue(max(5, min(45, current_vad)))
        vad_layout.addWidget(self.slider_vad)

        self.chk_sound_effects = QCheckBox("Suoni brevi all'avvio e alla fine")
        self.chk_sound_effects.setChecked(self.config.get("play_sound_effects", True))
        vad_layout.addWidget(self.chk_sound_effects)

        layout.addWidget(group_vad)
        layout.addStretch()
        return widget

    def _toggle_mic_test(self):
        if self.test_recorder is not None:
            self.test_recorder.stop_recording()
            self.test_recorder = None
            self.btn_test_mic.setText("Prova microfono")
            self.mic_level_bar.setValue(0)
        else:
            dev_idx = self.combo_devices.currentData()
            self.test_recorder = AudioRecorder(
                on_amplitude=lambda amp: self.mic_level_bar.setValue(int(amp * 100))
            )
            self.test_recorder.set_device(dev_idx)
            if self.test_recorder.start_recording():
                self.btn_test_mic.setText("Ferma prova")
            else:
                self.test_recorder = None
                show_message(self, "warning", "Microfono", "Impossibile aprire il microfono selezionato.")

    # =========================================================================
    # TAB 4: TASTI & TRIGGER
    # =========================================================================

    def _create_hotkey_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)

        group_trigger = QGroupBox("Tasto di attivazione")
        trig_layout = QVBoxLayout(group_trigger)

        trig_layout.addWidget(QLabel("Tasto globale"))
        self.combo_hotkey = QComboBox()
        self.combo_hotkey.addItem("F8 (consigliato)", "F8")
        self.combo_hotkey.addItem("F9", "F9")
        self.combo_hotkey.addItem("F10", "F10")
        self.combo_hotkey.addItem("F12", "F12")
        self.combo_hotkey.addItem("Ctrl + Alt + Spazio", "CTRL+ALT+SPACE")
        self.combo_hotkey.addItem("Ctrl + Shift + Spazio", "CTRL+SHIFT+SPACE")

        idx = self.combo_hotkey.findData(self.config.get("hotkey", "F8").upper())
        if idx >= 0:
            self.combo_hotkey.setCurrentIndex(idx)
        trig_layout.addWidget(self.combo_hotkey)

        trig_layout.addWidget(QLabel("Modalità"))
        self.combo_mode = QComboBox()
        self.combo_mode.addItem("Toggle (premi per parlare, ripremi per inserire)", "toggle")
        self.combo_mode.addItem("Push-to-talk (tieni premuto mentre parli)", "push_to_talk")

        idx_m = self.combo_mode.findData(self.config.get("hotkey_mode", "toggle"))
        if idx_m >= 0:
            self.combo_mode.setCurrentIndex(idx_m)
        trig_layout.addWidget(self.combo_mode)
        layout.addWidget(group_trigger)

        group_options = QGroupBox("Inserimento e avvio")
        opt_layout = QVBoxLayout(group_options)

        self.chk_auto_paste = QCheckBox("Inserisce il testo dove stai scrivendo")
        self.chk_auto_paste.setChecked(self.config.get("auto_paste", True))
        opt_layout.addWidget(self.chk_auto_paste)

        self.chk_startup = QCheckBox("Apre OpenFlow all'accesso di Windows")
        self.chk_startup.setChecked(self._is_launch_on_startup_enabled())
        opt_layout.addWidget(self.chk_startup)

        layout.addWidget(group_options)
        layout.addStretch()
        return widget

    # =========================================================================
    # TAB 5: STILI & LESSICO
    # =========================================================================

    def _create_presets_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)

        group_preset = QGroupBox("Stile predefinito")
        pres_layout = QVBoxLayout(group_preset)

        self.combo_preset = QComboBox()
        self.combo_preset.addItem("Naturale - fluido per chat e messaggi", "casual")
        self.combo_preset.addItem("Formale - email e documenti", "professional")
        self.combo_preset.addItem("Sintesi - solo i fatti", "concise")
        self.combo_preset.addItem("Tecnico - codice, comandi e nomi tecnici", "technical")

        idx_p = self.combo_preset.findData(self.config.get("active_preset", "casual"))
        if idx_p >= 0:
            self.combo_preset.setCurrentIndex(idx_p)
        pres_layout.addWidget(self.combo_preset)

        info_chip = QLabel("Si cambia anche dal chip sulla pillola.")
        info_chip.setStyleSheet("color: #726D66; font-size: 12px;")
        pres_layout.addWidget(info_chip)
        layout.addWidget(group_preset)

        group_vocab = QGroupBox("Vocabolario")
        voc_layout = QVBoxLayout(group_vocab)
        voc_layout.addWidget(QLabel("Nomi e termini separati da virgola"))
        self.input_vocab = QTextEdit()
        self.input_vocab.setPlaceholderText("OpenFlow, Bocelli, PySide6, AMD, Ryzen, RTX...")
        self.input_vocab.setText(self.config.get("custom_vocabulary", ""))
        self.input_vocab.setFixedHeight(75)
        voc_layout.addWidget(self.input_vocab)
        layout.addWidget(group_vocab)

        layout.addStretch()
        return widget

    # =========================================================================
    # REGISTRY AVVIO WINDOWS
    # =========================================================================

    def _is_launch_on_startup_enabled(self) -> bool:
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0, winreg.KEY_READ
            )
            val, _ = winreg.QueryValueEx(key, "OpenFlow")
            winreg.CloseKey(key)
            return bool(val)
        except Exception:
            return False

    def _set_launch_on_startup(self, enable: bool):
        import os
        import sys
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
            if enable:
                if getattr(sys, "frozen", False):
                    # Eseguibile PyInstaller: "C:\...\OpenFlow.exe"
                    cmd = f'"{sys.executable}"'
                else:
                    # Modalità sviluppatore: usa pythonw per evitare la finestra console
                    python_exe = sys.executable
                    pythonw = os.path.join(os.path.dirname(python_exe), "pythonw.exe")
                    if os.path.exists(pythonw):
                        python_exe = pythonw
                    script = os.path.abspath(sys.argv[0])
                    cmd = f'"{python_exe}" "{script}"'
                winreg.SetValueEx(key, "OpenFlow", 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(key, "OpenFlow")
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
        except Exception as e:
            print(f"[Settings] Errore registro di sistema: {e}")

    # =========================================================================
    # SALVATAGGIO
    # =========================================================================

    def _save_and_close(self):
        if self.test_recorder:
            self.test_recorder.stop_recording()
            self.test_recorder = None

        new_settings = {
            "active_provider": self.combo_provider.currentData(),
            "groq_api_key": self.input_groq_key.text().strip(),
            "gemini_api_key": self.input_gemini_key.text().strip(),
            "openai_api_key": self.input_openai_key.text().strip(),
            "input_device_index": self.combo_devices.currentData(),
            "silence_threshold_rms": float(self.slider_vad.value()) / 1000.0,
            "play_sound_effects": self.chk_sound_effects.isChecked(),
            "hotkey": self.combo_hotkey.currentData(),
            "hotkey_mode": self.combo_mode.currentData(),
            "auto_paste": self.chk_auto_paste.isChecked(),
            "active_preset": self.combo_preset.currentData(),
            "island_opacity": float(self.slider_opacity.value()) / 100.0,
            "pill_minimized": self.chk_minimized.isChecked(),
            "custom_vocabulary": self.input_vocab.toPlainText().strip()
        }

        self.config.update(new_settings)
        self._set_launch_on_startup(self.chk_startup.isChecked())

        if self.island:
            self.island.active_preset = self.combo_preset.currentData()
            self.island.set_minimized(self.chk_minimized.isChecked(), persist=False)
            self.island.reposition()
            self.island.update()

        self.accept()
