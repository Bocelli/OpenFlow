# OpenFlow Desktop (Windows) — Dettatura vocale IA

Clone open source e senza abbonamento di **Wispr Flow** per Windows 10/11.
Parli, OpenFlow trascrive con Whisper (Groq o OpenAI) o Gemini e rifinisce il testo con un LLM.
Usa le tue chiavi API: **Groq** e **Gemini** sono gratuiti, **OpenAI** è a consumo.

> La guida completa per Android e Windows si trova nel [README principale](../README.md).

---

## Installazione

1. Scarica ed esegui [`releases/desktop/OpenFlow-Setup-v1.1.1.exe`](../releases/desktop/OpenFlow-Setup-v1.1.1.exe).
2. Se Windows SmartScreen mostra un avviso (eseguibile non firmato) scegli *Ulteriori informazioni → Esegui comunque*.
3. L'installer non richiede privilegi di amministratore e crea le scorciatoie su Desktop e Menu Start.
4. Al primo avvio si apre la finestra Impostazioni: scegli il provider, incolla la chiave API e premi **Verifica connessione**.

Chiavi API:
- Groq (gratis): https://console.groq.com/keys
- Google Gemini (gratis): https://aistudio.google.com/app/apikey
- OpenAI (a consumo): https://platform.openai.com/api-keys

---

## Caratteristiche

- **Trascrizione veloce**: Groq Whisper `whisper-large-v3-turbo`, OpenAI `whisper-1` o Gemini multimodale.
- **Rifinitura LLM**: rimuove esitazioni, corregge refusi fonetici, aggiunge punteggiatura e paragrafi.
- **4 stili** (Naturale, Formale, Sintesi, Tecnico) più il vocabolario personalizzato.
- **Pillola fluttuante in grafite e ambra**: trascinabile, aggancio magnetico ai bordi, posizione memorizzata, nessun furto di focus (`WS_EX_NOACTIVATE`).
- **Pillola minimizzabile a icona**: premi il pulsante **–** a destra della pillola per ridurla a una semplice icona circolare. Un clic sull'icona la riespande. Anche da tray: *Riduci a Icona / Espandi Pillola*.
- **Stato visibile anche da icona**: glifo a riposo, equalizzatore in ascolto, arco in elaborazione, spunta di successo, errore.
- **Chip preset cliccabile** sulla pillola per cambiare stile al volo (anche dal menu tray).
- **Iniezione testo**: `Ctrl+V` via `SendInput` con salvataggio e ripristino degli appunti. Se l'incolla automatico è disattivato, il testo viene copiato negli appunti.
- **Filtro anti-silenzio e anti-allucinazione**: soglia VAD RMS e scarto delle frasi tipiche di Whisper sul rumore di fondo.
- **Tray icon**: mostra/nascondi pillola, riduci/espandi, preset, impostazioni, esci.
- **Avvio con Windows** opzionale.
- **Log rotante** in `%USERPROFILE%\.openflow\openflow.log`.

---

## Comandi rapidi

| Comando | Azione |
| :--- | :--- |
| **F8** (o F9/F10/F12, Ctrl+Alt+Spazio, Ctrl+Shift+Spazio) | Avvia/ferma dettatura (Toggle) oppure tieni premuto e rilascia (Push-to-Talk) |
| **Trascina la pillola** | Spostala; si aggancia ai bordi |
| **Clic sul chip** | Cambia preset: Casual → Formale → Sintesi → Tecnico |
| **Pulsante –** | Riduce la pillola a icona |
| **Clic sull'icona** | Riespande la pillola |
| **Doppio clic sulla pillola** | Apre le Impostazioni |
| **Clic sull'icona nel tray** | Mostra/nascondi la pillola; doppio clic apre le Impostazioni |

---

## Dati e configurazione

- `%USERPROFILE%\.openflow\config.json` — impostazioni e chiavi API (in chiaro nel profilo utente)
- `%USERPROFILE%\.openflow\openflow.log` — log applicativo

---

## Avvio da sorgente (sviluppatori)

```powershell
cd desktop
python -m pip install -r requirements.txt
python main.py
```

Per creare eseguibile e installer:

```powershell
cd desktop
build_installer.bat
# Installer: dist\installer\OpenFlow-Setup-v1.1.1.exe
```

Requisiti di build: Python 3.10+, PyInstaller, Inno Setup 6.

---

## Risoluzione problemi

| Problema | Soluzione |
| :--- | :--- |
| L'incolla non arriva in un'app | Se l'app è amministratore, avvia OpenFlow come amministratore |
| Nessun audio | Controlla il microfono in *Audio & Mic → Test Volume Microfono* |
| "Silenzio rilevato" | Abbassa la soglia VAD o avvicina il microfono |
| Errore 404/429 Groq | OpenFlow seleziona da solo i modelli attivi; controlla chiave e limiti del piano |
| SmartScreen blocca l'installer | *Ulteriori informazioni → Esegui comunque* (eseguibile non firmato) |
