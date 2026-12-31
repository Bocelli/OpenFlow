"""OpenFlow PC - Global Keyboard Hook & Hotkey Manager
Intercetta le scorciatoie di sistema globali tramite pynput in background.
Supporta sia la modalità "Toggle" (premi per avviare / premi per terminare)
sia la modalità "Push-to-Talk" (tieni premuto per parlare / rilascia per trascrivere).
"""

from typing import Callable, Optional, Set
from pynput import keyboard


class GlobalHotkeyManager:
    def __init__(
        self,
        hotkey_str: str = "F8",
        mode: str = "toggle",
        on_start: Optional[Callable[[], None]] = None,
        on_stop: Optional[Callable[[], None]] = None,
    ):
        self.hotkey_str = hotkey_str.upper()
        self.mode = mode.lower()  # "toggle" oppure "push_to_talk"
        self.on_start = on_start
        self.on_stop = on_stop

        self.listener: Optional[keyboard.Listener] = None
        self.is_active = False
        self.is_key_down = False
        self.pressed_keys: Set[keyboard.Key] = set()

    def update_settings(self, hotkey_str: str, mode: str) -> None:
        self.hotkey_str = hotkey_str.upper()
        self.mode = mode.lower()

    def start(self) -> None:
        if self.listener is not None:
            return
        self.listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        )
        self.listener.daemon = True
        self.listener.start()

    def stop(self) -> None:
        if self.listener is not None:
            self.listener.stop()
            self.listener = None

    def _matches_hotkey(self, key) -> bool:
        """Controlla se il tasto premuto corrisponde alla combinazione o al tasto singolo configurato."""
        key_name = ""
        if isinstance(key, keyboard.Key):
            key_name = key.name.upper()  # es. "F8", "SPACE", "ALT_R"
        elif hasattr(key, "char") and key.char:
            key_name = key.char.upper()

        # Controllo tasti funzione (es. F8, F9, F12)
        if self.hotkey_str in (key_name, f"KEY.{key_name}"):
            return True

        # Controllo scorciatoie composite (es. CTRL+ALT+SPACE)
        if "+" in self.hotkey_str:
            parts = [p.strip().upper() for p in self.hotkey_str.split("+")]
            target_key = parts[-1]
            modifiers = set(parts[:-1])

            # Verifica tasto principale
            if key_name != target_key and f"KEY.{key_name}" != target_key:
                return False

            # Verifica modificatori correnti
            has_ctrl = any(k in (keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r) for k in self.pressed_keys)
            has_alt = any(k in (keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r) for k in self.pressed_keys)
            has_shift = any(k in (keyboard.Key.shift, keyboard.Key.shift_l, keyboard.Key.shift_r) for k in self.pressed_keys)

            if "CTRL" in modifiers and not has_ctrl:
                return False
            if "ALT" in modifiers and not has_alt:
                return False
            if "SHIFT" in modifiers and not has_shift:
                return False
            return True

        return False

    def _on_press(self, key) -> None:
        self.pressed_keys.add(key)

        if not self._matches_hotkey(key):
            return

        # Prevenzione auto-repeat del tasto quando tenuto premuto
        if self.is_key_down:
            return
        self.is_key_down = True

        if self.mode == "push_to_talk":
            if not self.is_active:
                self.is_active = True
                if self.on_start:
                    self.on_start()
        else:  # Toggle mode
            if not self.is_active:
                self.is_active = True
                if self.on_start:
                    self.on_start()
            else:
                self.is_active = False
                if self.on_stop:
                    self.on_stop()

    def _on_release(self, key) -> None:
        try:
            self.pressed_keys.discard(key)
        except Exception:
            pass

        if self._matches_hotkey(key):
            self.is_key_down = False
            if self.mode == "push_to_talk":
                if self.is_active:
                    self.is_active = False
                    if self.on_stop:
                        self.on_stop()
