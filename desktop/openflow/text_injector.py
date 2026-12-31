"""OpenFlow PC - Text Injector
Inietta il testo trascritto e formattato direttamente nel campo attivo dell'applicazione corrente
utilizzando la sequenza Win32 SendInput (Ctrl+V) con salvataggio e ripristino automatico degli appunti.
"""

import ctypes
import threading
import time
import win32clipboard
import win32con
from ctypes import wintypes
from typing import Optional

# Definizione strutture Win32 SendInput
user32 = ctypes.windll.user32

PUL = ctypes.POINTER(ctypes.c_ulong)


class KeyBdInput(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", PUL),
    ]


class HardwareInput(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class MouseInput(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", PUL),
    ]


class Input_I(ctypes.Union):
    _fields_ = [("ki", KeyBdInput), ("mi", MouseInput), ("hi", HardwareInput)]


class Input(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("ii", Input_I)]


INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
VK_CONTROL = 0x11
VK_V = 0x56


class TextInjector:
    """Gestisce l'iniezione del testo nel campo attivo con preservazione degli appunti."""

    @staticmethod
    def _get_clipboard_text() -> Optional[str]:
        try:
            win32clipboard.OpenClipboard()
            if win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
                data = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
                return data
            return None
        except Exception:
            return None
        finally:
            try:
                win32clipboard.CloseClipboard()
            except Exception:
                pass

    @staticmethod
    def _set_clipboard_text(text: str) -> bool:
        for _ in range(5):
            try:
                win32clipboard.OpenClipboard()
                win32clipboard.EmptyClipboard()
                win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
                return True
            except Exception:
                time.sleep(0.02)
            finally:
                try:
                    win32clipboard.CloseClipboard()
                except Exception:
                    pass
        return False

    @classmethod
    def _send_ctrl_v(cls) -> None:
        """Invia una sequenza pulita Ctrl+V via Win32 SendInput ad alta precisione."""
        extra = ctypes.c_ulong(0)
        p_extra = ctypes.pointer(extra)

        inputs = (Input * 4)()

        # 1. Ctrl DOWN
        inputs[0].type = INPUT_KEYBOARD
        inputs[0].ii.ki = KeyBdInput(VK_CONTROL, 0, 0, 0, p_extra)

        # 2. V DOWN
        inputs[1].type = INPUT_KEYBOARD
        inputs[1].ii.ki = KeyBdInput(VK_V, 0, 0, 0, p_extra)

        # 3. V UP
        inputs[2].type = INPUT_KEYBOARD
        inputs[2].ii.ki = KeyBdInput(VK_V, 0, KEYEVENTF_KEYUP, 0, p_extra)

        # 4. Ctrl UP
        inputs[3].type = INPUT_KEYBOARD
        inputs[3].ii.ki = KeyBdInput(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0, p_extra)

        user32.SendInput(4, ctypes.pointer(inputs), ctypes.sizeof(Input))

    @classmethod
    def copy_text(cls, text: str) -> bool:
        """Copia il testo negli appunti senza incollarlo (usato quando l'incolla automatico e disattivato)."""
        if not text:
            return False
        return cls._set_clipboard_text(text)

    @classmethod
    def paste_text(cls, text: str, restore_clipboard: bool = True) -> bool:
        """
        Copia il testo negli appunti, invia Ctrl+V all'app in primo piano
        e ripristina il vecchio contenuto della clipboard dopo 150ms.
        """
        if not text:
            return False

        # 1. Memorizza gli appunti precedenti
        prev_clipboard = cls._get_clipboard_text() if restore_clipboard else None

        # 2. Inserisce il testo nuovo
        if not cls._set_clipboard_text(text):
            return False

        # 3. Breve attesa per sincronizzazione sistema
        time.sleep(0.03)

        # 4. Esegue Ctrl+V nell'applicazione attiva
        cls._send_ctrl_v()

        # 5. Ripristino asincrono in background per non bloccare la UI
        if restore_clipboard and prev_clipboard is not None:
            def _restore():
                time.sleep(0.20)  # Tempo congruo per consentire all'app bersaglio di leggere il buffer
                cls._set_clipboard_text(prev_clipboard)

            threading.Thread(target=_restore, daemon=True).start()

        return True
