# OpenFlow — Dettatura vocale IA per Android e Windows

OpenFlow è un'alternativa open source e senza abbonamento a **Wispr Flow**.
Detti la tua voce e OpenFlow la trasforma in testo pulito, formattato e pronto da inviare.
Funziona su **Android** (bolla Dynamic Island agganciata al foro della fotocamera) e su **Windows** (pillola fluttuante minimizzabile a icona).

Usa le tue chiavi API personali (**BYOK**, Bring Your Own Key):
puoi iniziare gratis con **Groq** o **Google Gemini**, oppure usare **OpenAI** pagando solo il consumo reale.

> Progetto non ufficiale, non affiliato a Wispr Flow, Groq, Google o OpenAI.

---

## Scarica subito

| Piattaforma | File | Note |
| :--- | :--- | :--- |
| **Android** (consigliata) | [`releases/OpenFlow-Release-C-NotchDocked.apk`](releases/OpenFlow-Release-C-NotchDocked.apk) | Dynamic Island universale, zero root, Android 8+ |
| **Android** (Xiaomi HyperOS) | [`releases/OpenFlow-Release-A-HyperOS.apk`](releases/OpenFlow-Release-A-HyperOS.apk) | Versione sperimentale con Super Island HyperOS / LSPosed |
| **Windows 10/11** | [`releases/desktop/OpenFlow-Setup-v1.1.1.exe`](releases/desktop/OpenFlow-Setup-v1.1.1.exe) | Installer completo, non richiede privilegi di amministratore |
| **Brochure** | [`brochure/OpenFlow-Brochure.html`](brochure/OpenFlow-Brochure.html) · [`brochure/OpenFlow-Brochure.pdf`](brochure/OpenFlow-Brochure.pdf) | Presentazione e guida rapida |

---

## Come funziona

1. **Parli** — Tieni premuto o tocca la bolla/pillola di OpenFlow e pronuncia la frase.
2. **Trascrizione** — L'audio va direttamente al provider scelto: Whisper di Groq/OpenAI oppure l'audio multimodale di Gemini.
3. **Rifinitura** — Un modello linguistico corregge refusi fonetici, aggiunge punteggiatura, crea paragrafi e applica lo stile scelto.
4. **Inserimento** — Il testo viene inserito nel campo attivo (Android) oppure incollato con `Ctrl+V` nell'app in primo piano (Windows).

Nessun server OpenFlow si frappone: le chiamate partono dal tuo dispositivo e vanno al provider che hai configurato.

---

## Provider IA e chiavi API

OpenFlow funziona con uno dei seguenti provider, selezionabile nelle Impostazioni.

| Provider | Costo | Come ottenere la chiave | Note |
| :--- | :--- | :--- | :--- |
| **Groq** (consigliato) | Gratis | [console.groq.com/keys](https://console.groq.com/keys) | Latenza molto bassa (~200 ms). Modello Whisper + LLM con selezione automatica dei modelli attivi |
| **Google Gemini** | Gratis (AI Studio) | [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) | Trascrizione e formattazione multimodale in un'unica chiamata |
| **OpenAI** | A consumo | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) | Whisper-1 + GPT-4o-mini. Carichi credito e paghi solo i token usati |

Consiglio: inizia con **Groq**. È gratuito e normalmente il più veloce. Puoi cambiare provider in qualsiasi momento senza perdere le altre chiavi.

---

## Guida Android

### 1. Installazione

1. Scarica [`releases/OpenFlow-Release-C-NotchDocked.apk`](releases/OpenFlow-Release-C-NotchDocked.apk) sul telefono.
2. Apri il file e consenti l'installazione da questa fonte se Android lo chiede.
3. In alternativa, da PC con ADB:
   ```bash
   adb install -r -d releases/OpenFlow-Release-C-NotchDocked.apk
   ```

Requisiti: **Android 8.0 o superiore**, telefono con fotocamera in un foro (punch-hole) o notch.

### 2. Configurazione guidata

Al primo avvio si apre una procedura in 4 passi:

1. **Scegli il provider** e incolla la chiave API (c'è il pulsante "Incolla" e il link diretto al portale).
2. **Concedi i permessi**:
   - **Accessibilità OpenFlow** — serve per rilevare il campo di testo e inserire la trascrizione. Si abilita in *Impostazioni → Accessibilità → App installate → OpenFlow*.
   - **Microfono** — per registrare la voce.
   - **Disegna su altre app (Overlay)** — per mostrare la bolla sopra le altre app.
   - **Batteria senza limiti** — per evitare che Android chiuda OpenFlow in background.
   - **Ottimizzazione del produttore** — la guida integrata propone i passaggi per Xiaomi/MIUI/HyperOS, Samsung, OnePlus, OPPO/Realme, Huawei, vivo, ASUS, Pixel.
3. **Vocabolario personalizzato** — inserisci nomi propri, brand e termini tecnici separati da virgola (es. `OpenFlow, Groq, RTX 4070, 5800X3D`). Vengono passati a Whisper e all'LLM.
4. **Gesti della bolla** — riepilogo dei comandi.

Puoi riaprire questa procedura da *Strumenti & Guida → Rivedi Configurazione Guidata*.

### 3. Usare la bolla Dynamic Island

La bolla vive sul foro della fotocamera: a riposo è un anello discreto, durante la dettatura si allarga a due ali lasciando il foro libero.

| Gesto | Azione |
| :--- | :--- |
| **Tocco singolo** | Avvia la registrazione. Tocco singolo successivo: ferma, elabora e inserisce il testo |
| **Tocco lungo (push-to-talk)** | Tieni premuto per parlare, rilascia per trascrivere e inserire |
| **Doppio tocco** a riposo | Cambia stile al volo (Naturale → Whisper Diretto → Professionale → Elenchi → Prompt IA) |
| **Trascina verso il basso** durante registrazione/elaborazione | Annulla senza inviare nulla |
| **Tocco durante l'elaborazione** | Annulla l'elaborazione in corso |

Comportamento automatico:
- La bolla compare quando tocchi un campo di testo o si apre la tastiera (opzione *Mostra solo su campi di testo*, attiva di default).
- Dopo 3,5 secondi di inattività va in **Stealth Mode** (opacità ridotta) per non coprire i contenuti.
- Su app bancarie, password manager e campi password la bolla si nasconde e il testo non viene salvato nella cronologia.
- Se lo schermo si spegne, registrazione ed elaborazione vengono annullate e l'overlay si nasconde.

### 4. Calibrazione del foro

In *Calibrazione Dynamic Island* puoi:
- spostare la bolla su/giù di 1 dp alla volta;
- premere **Allinea al foro** per allinearla automaticamente al punch-hole tramite `DisplayCutout`;
- regolare l'offset orizzontale a passi di 1 o 10 dp (utile per fori laterali come OnePlus 8T).

### 5. Stili di scrittura

| Stile | Uso consigliato |
| :--- | :--- |
| **Naturale** | Chat e messaggi: testo logico, paragrafi per argomento, tono personale |
| **Whisper Diretto** | Latenza minima: solo trascrizione Whisper, senza passaggio LLM |
| **Professionale** | Email di lavoro e comunicazioni formali |
| **Elenchi** | Riassunto in punti chiave |
| **Prompt** | Trasforma il parlato in un prompt chiaro per ChatGPT/Claude |

### 6. Altri strumenti Android

- **Cronologia**: ultime 50 trascrizioni salvate offline nell'app (copia, elimina, svuota).
- **Diagnostica**: genera un report con dispositivo, permessi, configurazione (chiavi mascherate) e logcat; condividilo o copialo.
- **Aggiornamenti GitHub**: controlla `version.json` e, se c'è una nuova versione, scarica e installa l'APK direttamente dall'app.
- **Tile nei Quick Settings**: mostra/nasconde la bolla con un tocco dalla tendina notifiche.
- **Notifica persistente**: mantiene attivo il servizio di accessibilità.

### Risoluzione problemi Android

| Problema | Soluzione |
| :--- | :--- |
| La bolla non compare | Verifica Accessibilità, Overlay e Microfono in *Stato Sistema & Permessi*. Prova *Mostra Ora* |
| La bolla scompare dopo un po' | Disattiva l'ottimizzazione batteria e segui la guida del tuo produttore. Su Xiaomi/OPPO abilita l'avvio automatico |
| Errore 404 sul modello Groq | OpenFlow interroga `/models` e sceglie un modello attivo. Se l'errore resta, verifica la chiave o riprova più tardi |
| Errore 429 (limite) | Stai superando il limite gratuito del provider: attendi qualche secondo o passa a un altro provider |
| Il testo non viene inserito | Alcune app (WebView, giochi) non espongono il campo all'accessibilità. OpenFlow copia comunque il testo negli appunti: incollalo manualmente |
| Su app bancarie non succede nulla | È voluto: l'overlay e l'inserimento sono bloccati per sicurezza |
| Dopo un aggiornamento il servizio è "andato in errore" | Apri l'app: se hai concesso `WRITE_SECURE_SETTINGS` via ADB il servizio si ripristina da solo, altrimenti disattiva e riattiva OpenFlow in Accessibilità |

---

## Guida Windows (Desktop)

La versione PC si trova nella cartella [`desktop/`](desktop/).
Vedi anche [`desktop/README.md`](desktop/README.md).

### 1. Installazione

1. Scarica [`releases/desktop/OpenFlow-Setup-v1.1.1.exe`](releases/desktop/OpenFlow-Setup-v1.1.1.exe).
2. Avvia l'installer. Windows SmartScreen può mostrare un avviso perché l'eseguibile non è firmato: scegli *Ulteriori informazioni → Esegui comunque*.
3. L'installer non richiede privilegi di amministratore, crea le scorciatoie su Desktop e Menu Start e aggiunge la disinstallazione in *Impostazioni → App*.
4. Al primo avvio si apre la finestra Impostazioni: incolla la chiave API del provider scelto e premi **Verifica connessione**.

Requisiti: **Windows 10 o 11**, microfono funzionante, connessione a Internet.

### 2. Usare la pillola fluttuante

La pillola non ruba mai il focus: puoi dettare dentro Word, VS Code, browser, Telegram, terminale, ecc. senza perdere il cursore.

| Comando | Azione |
| :--- | :--- |
| **F8** (configurabile: F9/F10/F12, Ctrl+Alt+Spazio, Ctrl+Shift+Spazio) | In modalità *Toggle*: premi per iniziare, ripremi per fermare e incollare. In *Push-to-Talk*: tieni premuto mentre parli, rilascia per incollare |
| **Trascina la pillola** | Spostala dove vuoi; si aggancia ai bordi e ricorda la posizione |
| **Clic sul chip a destra** (Naturale / Formale / Sintesi / Tecnico) | Cambia stile di scrittura al volo |
| **Pulsante – a destra** | **Minimizza la pillola in una semplice icona circolare** |
| **Clic sull'icona ridotta** | Riespande la pillola nella posizione attuale |
| **Doppio clic sulla pillola** | Apre le Impostazioni |
| **Icona nella barra di sistema** | Mostra/nascondi pillola, riduci/espandi, cambia preset, apri Impostazioni, Esci |

La pillola ridotta a icona continua a mostrare lo stato:
- **a riposo**: marchio a 3 tacche con spia ambra;
- **in ascolto**: tacche che seguono la voce con spia rossa di registrazione;
- **in elaborazione**: arco rotante ambra;
- **completato**: spunta verde spenta;
- **errore**: punto esclamativo rosso.

Anche l'icona ridotta è trascinabile e si aggancia ai bordi.

### 3. Impostazioni principali

- **Motore IA**: provider, tre chiavi API, pulsante *Verifica connessione*.
- **Pillola & Posizione**: avvio ridotto a icona, opacità, ripristino posizione al centro.
- **Audio & Mic**: scelta del microfono, test volume in tempo reale, soglia VAD anti-silenzio, segnali acustici.
- **Tasti & Trigger**: scorciatoia globale, modalità Toggle/Push-to-Talk, incolla automatico, avvio con Windows.
- **Stili & Lessico**: preset predefinito e vocabolario personalizzato.

Se disattivi *Incolla automaticamente*, il testo viene comunque copiato negli appunti (la pillola mostra "Copiato!").

### 4. Dati e log

- Configurazione: `%USERPROFILE%\.openflow\config.json`
- Log: `%USERPROFILE%\.openflow\openflow.log` (rotazione a 5 MB, 3 copie)

Le chiavi API su Windows sono salvate in `config.json` in chiaro nella cartella del tuo profilo. Proteggi l'account Windows e non condividere quel file.

### Risoluzione problemi Windows

| Problema | Soluzione |
| :--- | :--- |
| L'incolla non funziona in un'app | Se l'app di destinazione è eseguita come amministratore, avvia OpenFlow come amministratore (limite di sicurezza di Windows) |
| Nessun audio registrato | Controlla il microfono in *Audio & Mic* con il test volume e imposta il volume di sistema |
| "Silenzio rilevato" o nessuna trascrizione | Abbassa la soglia VAD nelle Impostazioni o avvicina il microfono |
| Errore chiave non configurata | Apri Impostazioni dal tray e inserisci la chiave del provider attivo |
| Non parte con Windows | Attiva *Avvia OpenFlow automaticamente all'accesso* nelle Impostazioni o rifai l'installazione con l'opzione di avvio automatico |
| Errore 404/429 Groq | OpenFlow prova automaticamente i modelli attivi del tuo account; verifica la chiave o i limiti del piano |

---

## Struttura del repository

```
.
├── app/                      # App Android (Kotlin + Jetpack Compose)
├── desktop/                  # App Windows (Python + PySide6)
│   ├── main.py
│   ├── openflow/             # Pipeline IA, audio, UI, tray
│   ├── installer.iss         # Script Inno Setup
│   └── build_installer.bat
├── releases/                 # APK Android e installer Windows pronti all'uso
├── brochure/                 # Brochure HTML e PDF
├── version.json              # Metadati aggiornamento Android
└── README.md
```

---

## Compilare da sorgente

### Android

Requisiti: JDK 17, Android SDK (compileSdk 34) e `local.properties` con `sdk.dir=/percorso/android-sdk`.

```bash
./gradlew testDebugUnitTest
./gradlew assembleDebug
# APK: app/build/outputs/apk/debug/app-debug.apk
```

### Windows

Requisiti: Python 3.10+ su Windows, Inno Setup 6 per l'installer.

```powershell
cd desktop
python -m pip install -r requirements.txt
python main.py
```

Per generare eseguibile e installer:

```powershell
cd desktop
build_installer.bat
# Installer: dist\installer\OpenFlow-Setup-v1.1.1.exe
```

---

## Privacy e sicurezza

- **Nessun server intermediario**: audio e testo vengono inviati solo al provider scelto.
- **Android**: le chiavi API e le preferenze sono salvate con `EncryptedSharedPreferences` (Keystore hardware quando disponibile). L'overlay è bloccato su app bancarie, password manager e campi password.
- **Windows**: la configurazione è in `%USERPROFILE%\.openflow\config.json`; nessuna telemetria.
- **Cronologia**: su Android le ultime 50 trascrizioni restano sul dispositivo; puoi svuotarle in qualsiasi momento.
- L'audio viene eliminato dal dispositivo dopo l'elaborazione.

---

## Novità v1.1.1

- **Nuova interfaccia** su Android e Windows: grafite caldo, alluminio spento e un solo accento ambra; rosso solo per registrazione ed errore, verde spento solo per successo.
- **Android**: ridisegnati bolla, configurazione guidata, schermata principale, cronologia, diagnostica, aggiornamenti e dialogo batteria.
- **Windows**: ridisegnati pillola, icona ridotta, impostazioni, menu nella barra di sistema e riquadri di messaggio.
- Tolti emoji, aloni colorati, etichette maiuscole e testi duplicati.
- Installer Windows e APK aggiornati alla v1.1.1.

---

## Novità v1.1.0

- **Windows**: pillola minimizzabile in una semplice icona circolare, con stato animato e trascinamento.
- **Windows**: corretto l'avvio automatico con Windows per l'eseguibile installato.
- **Windows**: con incolla automatico disattivato il testo viene copiato negli appunti e segnalato con "Copiato!".
- **Windows**: icona del tray e cambio preset aggiornano subito la pillola.
- **Android**: schermo spento annulla registrazione ed elaborazione e nasconde l'overlay.
- **Android**: corretto l'aggiornamento del permesso microfono nella configurazione guidata.
- **Android**: rimosso il nominativo personale dal vocabolario predefinito.
- **Android**: il filtro anti-allucinazione non scarta più "Ciao" detto da solo.
- **Android**: sistemati i test unitari e rimosso `local.properties` dal repository.
- Documentazione riscritta, brochure HTML/PDF aggiunta, installer Windows aggiornato.

---

## Crediti

OpenFlow è un progetto amatoriale open source.
Wispr Flow, Groq, Google Gemini e OpenAI sono marchi dei rispettivi proprietari.
