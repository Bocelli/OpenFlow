"""OpenFlow PC - Main Entry Point & Orchestrator
Coordina la barra di sistema, la pillola fluttuante (Dynamic Island), il microfono,
l'intercettazione dei tasti globali e l'iniezione automatica del testo in Windows.
"""

import os
import sys
import threading
import winsound
from PySide6.QtCore import QObject, Signal, Slot, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from openflow import __version__ as OPENFLOW_VERSION
from openflow.config import ConfigManager
from openflow.logger import logger
from openflow.audio_recorder import AudioRecorder
from openflow.ai_pipeline import AiPipelineClient
from openflow.keyboard_listener import GlobalHotkeyManager
from openflow.text_injector import TextInjector
from openflow.ui.floating_island import FloatingIsland
from openflow.ui.settings_dialog import SettingsDialog
from openflow.ui.tray_icon import OpenFlowTrayIcon, create_tray_icon_pixmap


class BridgeSignals(QObject):
    """Ponte tra i thread in background (audio/tastiera) e il thread UI principale di Qt."""
    sig_start = Signal()
    sig_stop = Signal()
    sig_audio_level = Signal(float)
    sig_processing = Signal(str)
    sig_done = Signal(str, str)   # (testo_formattato, messaggio)
    sig_error = Signal(str)       # (messaggio_errore)


class OpenFlowApp(QObject):
    def __init__(self, qapp: QApplication):
        super().__init__()
        self.qapp = qapp

        # 1. Configurazione & Client IA
        self.config = ConfigManager()
        self.ai_client = AiPipelineClient(self.config)

        # 2. Segnali Thread-Safe
        self.signals = BridgeSignals()
        self.signals.sig_start.connect(self._on_start_recording)
        self.signals.sig_stop.connect(self._on_stop_recording)
        self.signals.sig_audio_level.connect(self._on_audio_level)
        self.signals.sig_processing.connect(self._on_processing)
        self.signals.sig_done.connect(self._on_transcription_done)
        self.signals.sig_error.connect(self._on_transcription_error)

        # 3. Audio Recorder con ampiezza live
        self.recorder = AudioRecorder(
            silence_threshold_rms=self.config.get("silence_threshold_rms", 0.012),
            on_amplitude=lambda amp: self.signals.sig_audio_level.emit(amp)
        )
        self.recorder.set_device(self.config.get("input_device_index", None))

        # 4. Floating Island HUD
        self.island = FloatingIsland(self.config, on_clicked=self.open_settings)
        self.island.show()

        # 5. Icona Barra di Sistema (Tray Icon)
        self.tray = OpenFlowTrayIcon(
            self.config,
            on_open_settings=self.open_settings,
            on_toggle_island=self.toggle_island,
            on_toggle_minimize=self.toggle_island_minimize,
            on_preset_changed=self._on_tray_preset_changed,
            parent=self.qapp
        )
        self.tray.show()

        # 6. Global Hotkey Hook
        self.hotkey_manager = GlobalHotkeyManager(
            hotkey_str=self.config.get("hotkey", "F8"),
            mode=self.config.get("hotkey_mode", "toggle"),
            on_start=lambda: self.signals.sig_start.emit(),
            on_stop=lambda: self.signals.sig_stop.emit()
        )
        self.hotkey_manager.start()

        # Dialog Impostazioni (creato su richiesta)
        self.settings_dialog = None

        # Notifica discreta di benvenuto se è il primo avvio senza chiavi
        if not self.config.get("groq_api_key") and not self.config.get("gemini_api_key") and not self.config.get("openai_api_key"):
            QTimer.singleShot(800, self.open_settings)

    # =========================================================================
    # SUONI DI FEEDBACK DISCRETI
    # =========================================================================

    def _play_sound(self, frequency: int, duration_ms: int):
        if not self.config.get("play_sound_effects", True):
            return
        def _beep():
            try:
                winsound.Beep(frequency, duration_ms)
            except Exception:
                pass
        threading.Thread(target=_beep, daemon=True).start()

    # =========================================================================
    # CICLO DI REGISTRAZIONE & INIEZIONE
    # =========================================================================

    @Slot()
    def _on_start_recording(self):
        self._play_sound(1200, 60)
        self.recorder.silence_threshold_rms = self.config.get("silence_threshold_rms", 0.012)
        self.recorder.set_device(self.config.get("input_device_index", None))

        if self.recorder.start_recording():
            self.island.set_listening()
        else:
            self.island.set_error("Errore Microfono")

    @Slot()
    def _on_stop_recording(self):
        self._play_sound(800, 60)
        wav_bytes, status = self.recorder.stop_recording()

        if wav_bytes is None:
            # Silenzio o registrazione troppo corta
            print(f"[OpenFlow] Registrazione annullata: {status}")
            self.island.set_error(status)
            return

        # Avvio pipeline di trascrizione e post-elaborazione in thread separato
        provider = self.config.get("active_provider", "Groq").capitalize()
        self.island.set_processing(provider)

        def _worker():
            try:
                text, msg = self.ai_client.process_audio(wav_bytes)
                if text:
                    self.signals.sig_done.emit(text, msg)
                else:
                    self.signals.sig_error.emit(msg)
            except Exception as e:
                self.signals.sig_error.emit(str(e))

        threading.Thread(target=_worker, daemon=True).start()

    @Slot(float)
    def _on_audio_level(self, amp: float):
        self.island.update_audio_amplitude(amp)

    @Slot(str)
    def _on_processing(self, provider: str):
        self.island.set_processing(provider)

    @Slot(str, str)
    def _on_transcription_done(self, text: str, msg: str):
        logger.info(f"Trascrizione completata: '{text}' (status: {msg})")
        if self.config.get("auto_paste", True):
            # Incolla nell'applicazione attiva corrente
            success = TextInjector.paste_text(text, restore_clipboard=True)
            if success:
                if "Solo Trascritto" in msg:
                    self.island.set_error("⚠️ Solo Trascritto")
                else:
                    self.island.set_success("Incollato!")
            else:
                self.island.set_error("Errore Incolla")
        else:
            # Incolla automatico disattivato: copia il testo negli appunti
            if TextInjector.copy_text(text):
                self.island.set_success("Copiato!")
            else:
                self.island.set_error("Errore Appunti")

    @Slot(str)
    def _on_transcription_error(self, err_msg: str):
        print(f"[OpenFlow] Errore: {err_msg}")
        self.island.set_error(err_msg)

    # =========================================================================
    # GESTIONE FINESTRE
    # =========================================================================

    def open_settings(self):
        if self.settings_dialog is None:
            self.settings_dialog = SettingsDialog(self.config, self.ai_client, self.island)
            self.settings_dialog.finished.connect(self._on_settings_closed)

        self.settings_dialog.show()
        self.settings_dialog.raise_()
        self.settings_dialog.activateWindow()

    def _on_settings_closed(self):
        self.settings_dialog = None
        # Ricarica parametri dinamici
        self.island.reposition()
        self.island.set_idle()
        self.hotkey_manager.update_settings(
            self.config.get("hotkey", "F8"),
            self.config.get("hotkey_mode", "toggle")
        )

    def toggle_island(self):
        if self.island.isVisible():
            self.island.hide()
        else:
            self.island.show()
            self.island.set_idle()

    def toggle_island_minimize(self):
        if not self.island.isVisible():
            self.island.show()
            self.island.set_idle()
        self.island.toggle_minimized()

    def _on_tray_preset_changed(self, preset_key: str):
        self.island.active_preset = preset_key
        self.island.update()


def main():
    # Abilita High-DPI Scaling per monitor 2K / 4K / Ultrawide
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"

    app = QApplication(sys.argv)
    app.setApplicationName("OpenFlow")
    app.setOrganizationName("OpenFlow")
    app.setWindowIcon(QIcon(create_tray_icon_pixmap()))

    # Importante: non chiudere l'app quando si chiude la finestra impostazioni
    app.setQuitOnLastWindowClosed(False)

    openflow_app = OpenFlowApp(app)

    print("==================================================")
    print(f"  OpenFlow Desktop v{OPENFLOW_VERSION} avviato con successo!")
    print("  - Tasto di attivazione: F8                      ")
    print("  - Icona attiva nella barra delle applicazioni   ")
    print("==================================================")

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
