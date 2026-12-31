"""OpenFlow PC - Configuration Manager
Gestisce il salvataggio e caricamento persistente delle preferenze in ~/.openflow/config.json
Include coordinate salvate della pillola per ripristinare la posizione ovunque l'utente la sposti.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

CONFIG_DIR = Path.home() / ".openflow"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG: Dict[str, Any] = {
    # Provider IA (groq, gemini, openai)
    "active_provider": "groq",
    "groq_api_key": os.environ.get("GROQ_API_KEY", ""),
    "gemini_api_key": os.environ.get("GEMINI_API_KEY", ""),
    "openai_api_key": os.environ.get("OPENAI_API_KEY", ""),

    # Modelli & Fallback
    "groq_transcribe_model": "whisper-large-v3-turbo",
    "groq_llm_model": "openai/gpt-oss-120b",
    "groq_llm_fallback": "qwen/qwen3.8-27b",
    "gemini_model": "gemini-2.5-flash",
    "openai_transcribe_model": "whisper-1",
    "openai_llm_model": "gpt-4o-mini",

    # Preset di tono: "casual", "professional", "concise", "technical"
    "active_preset": "casual",

    # Scorciatoia globale & Trigger
    "hotkey": "F8",
    "hotkey_mode": "toggle",  # "toggle" oppure "push_to_talk"

    # Audio & Registrazione
    "input_device_index": None,  # None = microfono predefinito di sistema
    "language": "it",
    "silence_threshold_rms": 0.012,
    "min_speech_duration_s": 0.4,
    "play_sound_effects": True,

    # UI Pillola Fluttuante (Material 3 Style)
    "island_position": "top",  # "top", "bottom" o "custom"
    "pill_pos_x": None,        # Coordinate personalizzate salvate con trascinamento
    "pill_pos_y": None,
    "island_opacity": 0.96,
    "auto_hide_delay_ms": 1100,
    "pill_minimized": False,   # True = pillola ridotta a icona circolare

    # Comportamento
    "auto_paste": True,
    "custom_vocabulary": "",
    "launch_on_startup": False
}


class ConfigManager:
    """Caricamento, aggiornamento e persistenza delle impostazioni."""

    def __init__(self):
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        self.config: Dict[str, Any] = dict(DEFAULT_CONFIG)
        self.load()

    def load(self) -> None:
        if CONFIG_FILE.exists():
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                    self.config.update(saved)
            except Exception as e:
                print(f"[Config] Errore durante il caricamento del file di configurazione: {e}")
        else:
            self.save()

    def save(self) -> None:
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[Config] Errore durante il salvataggio del file di configurazione: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        return self.config.get(key, default if default is not None else DEFAULT_CONFIG.get(key))

    def set(self, key: str, value: Any) -> None:
        self.config[key] = value
        self.save()

    def update(self, mapping: Dict[str, Any]) -> None:
        self.config.update(mapping)
        self.save()
