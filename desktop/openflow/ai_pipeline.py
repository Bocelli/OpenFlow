"""OpenFlow PC - AI Pipeline Client
Gestisce la trascrizione ultra-rapida con Whisper (Groq/OpenAI) e la post-elaborazione
intelligente con LLM (Groq GPT-OSS / Qwen, Gemini 2.5 Flash, OpenAI GPT-4o-mini).
Include auto-discovery dinamico dei modelli disponibili su Groq e filtri regex anti-allucinazione.
"""

import json
import re
import requests
from typing import Dict, List, Optional, Tuple
from .config import ConfigManager
from .logger import logger

# Pattern noti di allucinazioni generate da Whisper quando l'audio contiene solo rumore di fondo o silenzi
HALLUCINATION_PATTERNS = [
    r"^grazie(\s+mille)?\s*(per\s+la\s+visione|per\s+l'ascolto)?[\.!]?$",
    r"^sottotitoli(\s+e\s+traduzione)?\s+a\s+cura\s+di.*$",
    r"^thank\s+you(\s+very\s+much)?(\s+for\s+watching)?[\.!]?$",
    r"^subtitles?\s+by.*$",
    r"^amara\.org.*$",
    r"^[ \t\r\n\.\,\!\?\-\_]*$"
]

PRESET_PROMPTS = {
    "casual": """Sei il motore di editing vocale intelligente di OpenFlow (in stile Wispr Flow).
Il tuo compito non è una trascrizione passiva: devi applicare LOGICA, COMPRENSIONE CONTESTUALE e CORREZIONE ATTIVA per trasformare il flusso di coscienza del parlato in un testo scritto ordinato, logico, scorrevole e di facile lettura.

PRINCIPIO FONDAMENTALE:
Ragiona sul significato di ciò che l'utente sta dicendo. Se il riconoscimento vocale ha preso un abbaglio o se chi parla ha fatto un piccolo lapsus, correggilo con intelligenza logica, preservando al 100% la sua voce autentica, il suo stile e la sua personalità.

REGOLE CHIAVE:
1. CORREZIONE ATTIVA E LOGICA:
   - Ricostruisci termini tecnici, numeri e componenti dal contesto (es. "50007X" vicino a "5600X" diventa "5700X"; "a bici" -> "ABC"; "40 70" con scheda video -> "RTX 4070"; "500 W Gold", ecc.).
   - Risolvi piccoli lapsus ed errori fonetici ("tecnica può prendere" -> "tecnicamente si può prendere").
2. SUDDIVISIONE IN PARAGRAFI PER ARGOMENTO (doppio a capo):
   - Se la dettatura tocca più argomenti o cambi di pensiero, dividila in paragrafi logici separati da un'interlinea vuota (doppio a capo).
   - Raggruppa le frasi collegate nello stesso paragrafo in modo coeso (NON spezzettare ogni singola frase a capo).
   - Se il messaggio è una battuta o risposta breve ("Ok perfetto, ci vediamo dopo!"), lascialo compatto.
3. PUNTEGGIATURA ESPRESSIVA E SCORREVOLE:
   - Usa virgole, punti, due punti (:) per introdurre spiegazioni, punti interrogativi ed esclamativi con ritmo naturale.
   - NON usare MAI virgolette caporali «...». Usa virgolette normali "..." solo per discorsi diretti.
4. FEDELTÀ ALLA VOCE DELL'UTENTE:
   - Non sterilizzare il linguaggio: se l'utente è informale o colorito ("Boh", "onestamente", "conta un cazzo", "tranquillo", "figo"), mantieni il suo registro autentico.
   - Elimina balbettii ("sto sto") ed esitazioni pure ("ehm", "uhm", "cioè diciamo").
   - Se l'utente corregge un lapsus al volo ("alle tre no anzi alle quattro"), tieni solo la versione definitiva ("alle quattro").
5. OUTPUT PURO:
   - Restituisci ESCLUSIVAMENTE il testo finale elaborato pronto all'invio, senza preamboli, senza commenti e senza virgolette di contorno.""",

    "professional": """Sei un editor vocale professionista per comunicazioni aziendali e formali (in stile Wispr Flow).
Il tuo compito è trasformare il parlato grezzo, rapido o informale in una comunicazione scritta impeccabile, cortese, chiara e ben strutturata.

REGOLE FONDAMENTALI:
1. REGISTRO FORMALE ED ELEGANTE:
   - Riscrivi il testo elevando il registro a un livello professionale, perfetto per email di lavoro, relazioni aziendali o documenti formali.
   - Riorganizza la sintassi eliminando forme colloquiali o disordinate, mantenendo intatto l'intento del messaggio.
2. STRUTTURA A PARAGRAFI:
   - Organizza il discorso in paragrafi logici separati da riga vuota, con formule di apertura e chiusura appropriate se il testo ha natura di messaggio/email.
3. PULIZIA TOTALE:
   - Rimuovi ogni esitazione, ripensamento, balbettio e intercalare.
   - Scrivi numeri, date e valute in formato corretto (es. "1.500 €", "24 ottobre").
4. PRECISIONE:
   - Preserva rigorosamente acronimi, codici di progetto, modelli hardware e nomi propri.
5. OUTPUT PURO:
   - Restituisci ESCLUSIVAMENTE il testo finale pronto per essere inviato, senza prefissi ("Ecco l'email:"), senza commenti e senza virgolette di contorno.""",

    "concise": """Sei un editor vocale per sintesi e appunti rapidi (in stile Wispr Flow).
Il tuo compito è estrarre l'essenza del discorso, rimuovendo ogni ridondanza, convenevole o parola superflua.

REGOLE FONDAMENTALI:
1. Rendi il testo estremamente conciso, diretto e schematico.
2. Se il discorso contiene più punti, task o azioni, organizzalo in un elenco puntato chiaro (- Punto 1, - Punto 2).
3. Elimina qualsiasi convenevole, preambolo o formula introduttiva.
4. Restituisci ESCLUSIVAMENTE il testo sintetico finale pronto all'uso.""",

    "technical": """Sei un editor vocale specializzato per sviluppatori software e tecnici IT (in stile Wispr Flow).
Il tuo compito è formattare con precisione chirurgica codice, comandi di terminale, parametri e terminologia tecnica.

REGOLE FONDAMENTALI:
1. Preserva rigorosamente la nomenclatura tecnica esatta: comandi bash/PowerShell, percorsi di file, estensioni, variabili in camelCase, snake_case o kebab-case, branch git, flag (-v, --help).
2. Correggi i fraintendimenti vocali dei termini tecnici (es. "piton" -> "Python", "gitte" -> "Git", "pai installer" -> "PyInstaller", "doker" -> "Docker", "kuber netes" -> "Kubernetes").
3. Mantieni la sintassi del codice intatta e formattata pulita.
4. Restituisci ESCLUSIVAMENTE il testo pulito pronto per essere incollato in un terminale, IDE o documentazione."""
}

# Modelli verificati e attivi su Groq per l'account
GROQ_PREFERRED_MODELS = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
    "allam-2-7b"
]


class AiPipelineClient:
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        self._cached_groq_model: Optional[str] = None

    def is_hallucination(self, text: str) -> bool:
        """Verifica se il testo corrisponde a un'allucinazione standard di Whisper."""
        cleaned = text.strip().lower()
        if len(cleaned) < 2:
            return True
        for pattern in HALLUCINATION_PATTERNS:
            if re.match(pattern, cleaned, re.IGNORECASE):
                return True
        return False

    def _clean_llm_output(self, text: str) -> str:
        """Elimina preamboli dell'assistente ('Ecco il testo:'), apici e virgolette racchiudenti."""
        cleaned = text.strip()
        # Rimuove prefissi tipici
        prefixes = [
            r'^(ecco\s+(il\s+)?testo\s+(riformattato|corretto|elaborato)?[:\s\-\n]+)',
            r'^(testo\s+(riformattato|corretto|elaborato)?[:\s\-\n]+)',
            r'^(output[:\s\-\n]+)',
            r'^(messaggio[:\s\-\n]+)'
        ]
        for p in prefixes:
            cleaned = re.sub(p, '', cleaned, flags=re.IGNORECASE).strip()

        # Rimuove virgolette esterne se racchiudono l'intero testo
        if (cleaned.startswith('"') and cleaned.endswith('"')) or (cleaned.startswith('“') and cleaned.endswith('”')):
            cleaned = cleaned[1:-1].strip()
        elif cleaned.startswith("'") and cleaned.endswith("'"):
            cleaned = cleaned[1:-1].strip()

        return cleaned

    def process_audio(self, wav_bytes: bytes) -> Tuple[Optional[str], str]:
        """
        Esegue l'intera pipeline di OpenFlow:
        1. Trascrizione audio con Whisper
        2. Controllo anti-allucinazione
        3. Formattazione intelligente del testo con il preset selezionato
        Restituisce (testo_finale_o_None, messaggio_di_stato).
        """
        provider = self.config.get("active_provider", "groq")
        preset = self.config.get("active_preset", "casual")
        custom_vocab = self.config.get("custom_vocabulary", "").strip()

        logger.info(f"Avvio elaborazione audio ({len(wav_bytes)} byte) con provider: '{provider}', preset: '{preset}'")

        # Step 1: Trascrizione Audio
        raw_text, error = self._transcribe_audio(wav_bytes, provider, custom_vocab)
        if error or not raw_text:
            logger.error(f"Trascrizione fallita: {error}")
            return None, error or "Trascrizione vuota"

        logger.info(f"Whisper STT riuscito: '{raw_text}'")

        # Step 2: Filtro anti-allucinazione
        if self.is_hallucination(raw_text):
            logger.warning(f"Allucinazione scartata da Whisper: '{raw_text}'")
            return None, "Scartata allucinazione da rumore di fondo"

        # Step 3: Post-elaborazione LLM
        polished_text, polish_error = self._polish_text(raw_text, provider, preset, custom_vocab)
        if polish_error or not polished_text:
            logger.warning(f"LLM fallito: {polish_error}. Applicato fallback Whisper grezzo.")
            return raw_text.strip(), f"Solo Trascritto (Errore IA: {polish_error})"

        final_clean = self._clean_llm_output(polished_text)
        logger.info(f"Testo finale riformattato ({preset}): '{final_clean}'")
        return final_clean, "Completato con successo"

    # =========================================================================
    # STEP 1: TRASCRIZIONE STT
    # =========================================================================

    def _transcribe_audio(self, wav_bytes: bytes, provider: str, custom_vocab: str) -> Tuple[Optional[str], Optional[str]]:
        if provider == "groq":
            return self._transcribe_groq(wav_bytes, custom_vocab)
        elif provider == "openai":
            return self._transcribe_openai(wav_bytes, custom_vocab)
        elif provider == "gemini":
            groq_key = self.config.get("groq_api_key", "").strip()
            if groq_key:
                return self._transcribe_groq(wav_bytes, custom_vocab)
            return self._transcribe_gemini_audio(wav_bytes, custom_vocab)
        else:
            return None, f"Provider non supportato: {provider}"

    def _transcribe_groq(self, wav_bytes: bytes, custom_vocab: str) -> Tuple[Optional[str], Optional[str]]:
        api_key = self.config.get("groq_api_key", "").strip()
        if not api_key:
            return None, "Chiave API Groq non configurata. Apri le Impostazioni."

        url = "https://api.groq.com/openai/v1/audio/transcriptions"
        headers = {"Authorization": f"Bearer {api_key}"}
        model = self.config.get("groq_transcribe_model", "whisper-large-v3-turbo")

        files = {"file": ("recording.wav", wav_bytes, "audio/wav")}
        data = {
            "model": model,
            "language": self.config.get("language", "it"),
            "temperature": 0.0,
            "response_format": "json"
        }
        if custom_vocab:
            data["prompt"] = custom_vocab

        try:
            resp = requests.post(url, headers=headers, files=files, data=data, timeout=12)
            if resp.status_code == 200:
                result = resp.json()
                return result.get("text", "").strip(), None
            else:
                return None, f"Groq STT HTTP {resp.status_code}: {resp.text}"
        except Exception as e:
            return None, f"Errore rete Groq STT: {e}"

    def _transcribe_openai(self, wav_bytes: bytes, custom_vocab: str) -> Tuple[Optional[str], Optional[str]]:
        api_key = self.config.get("openai_api_key", "").strip()
        if not api_key:
            return None, "Chiave API OpenAI non configurata."

        url = "https://api.openai.com/v1/audio/transcriptions"
        headers = {"Authorization": f"Bearer {api_key}"}
        model = self.config.get("openai_transcribe_model", "whisper-1")

        files = {"file": ("recording.wav", wav_bytes, "audio/wav")}
        data = {
            "model": model,
            "language": self.config.get("language", "it"),
            "temperature": 0.0,
            "response_format": "json"
        }
        if custom_vocab:
            data["prompt"] = custom_vocab

        try:
            resp = requests.post(url, headers=headers, files=files, data=data, timeout=14)
            if resp.status_code == 200:
                result = resp.json()
                return result.get("text", "").strip(), None
            else:
                return None, f"OpenAI STT HTTP {resp.status_code}: {resp.text}"
        except Exception as e:
            return None, f"Errore rete OpenAI STT: {e}"

    def _transcribe_gemini_audio(self, wav_bytes: bytes, custom_vocab: str) -> Tuple[Optional[str], Optional[str]]:
        api_key = self.config.get("gemini_api_key", "").strip()
        if not api_key:
            return None, "Chiave API Gemini non configurata."

        import base64
        b64_audio = base64.b64encode(wav_bytes).decode("utf-8")
        model = self.config.get("gemini_model", "gemini-2.5-flash")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

        prompt = "Trascrivi con precisione assoluta il parlato in questo file audio in italiano."
        if custom_vocab:
            prompt += f" Vocabolario personalizzato: {custom_vocab}."

        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "audio/wav", "data": b64_audio}}
                ]
            }],
            "generationConfig": {"temperature": 0.0}
        }

        try:
            resp = requests.post(url, json=payload, timeout=18)
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts:
                        return parts[0].get("text", "").strip(), None
                return None, "Risposta Gemini vuota"
            else:
                return None, f"Gemini Audio HTTP {resp.status_code}: {resp.text}"
        except Exception as e:
            return None, f"Errore rete Gemini Audio: {e}"

    # =========================================================================
    # STEP 2: POST-ELABORAZIONE CON LLM (TONE PRESETS & FORMATTING)
    # =========================================================================

    def _build_system_prompt(self, preset_key: str, custom_vocab: str) -> str:
        prompt_template = PRESET_PROMPTS.get(preset_key.lower(), PRESET_PROMPTS["casual"])
        vocab_clause = ""
        if custom_vocab:
            vocab_clause = f"\n\nGLOSSARIO E TERMINI PERSONALIZZATI (preserva e usa sempre l'ortografia esatta di questi nomi/termini):\n{custom_vocab}"

        anti_silence = "\n\nREGOLA CRITICA SILENZIO:\nSe l'input fornito dall'utente è vuoto, incomprensibile o corrisponde a una tipica allucinazione da rumore o sottotitolo (es. 'Grazie per la visione', 'Sottotitoli a cura di', 'Iscriviti al canale', '[Musica]' o simboli isolati), restituisci ESCLUSIVAMENTE una stringa vuota."

        return f"{prompt_template}{vocab_clause}{anti_silence}"

    def _discover_best_groq_model(self, api_key: str) -> List[str]:
        """Interroga Groq per conoscere i modelli LLM chat realmente abilitati sull'account utente."""
        try:
            r = requests.get(
                "https://api.groq.com/openai/v1/models",
                headers={"Authorization": f"Bearer {api_key}"},
                timeout=4.0
            )
            if r.status_code == 200:
                available = set(m["id"] for m in r.json().get("data", []))
                # Filtra modelli prioritari presenti sull'account
                matched = [p for p in GROQ_PREFERRED_MODELS if p in available]
                if matched:
                    return matched
                # Fallback: qualsiasi modello che non sia whisper o guard
                other = [m for m in available if "whisper" not in m and "guard" not in m and "orpheus" not in m]
                if other:
                    return other
        except Exception as e:
            logger.info(f"Auto-discovery modelli Groq offline: {e}")

        return GROQ_PREFERRED_MODELS

    def _polish_text(self, raw_text: str, provider: str, preset: str, custom_vocab: str) -> Tuple[Optional[str], Optional[str]]:
        system_prompt = self._build_system_prompt(preset, custom_vocab)

        if provider == "groq":
            return self._polish_groq(raw_text, system_prompt)
        elif provider == "gemini":
            return self._polish_gemini(raw_text, system_prompt)
        elif provider == "openai":
            return self._polish_openai(raw_text, system_prompt)
        else:
            return raw_text, None

    def _polish_groq(self, raw_text: str, system_prompt: str) -> Tuple[Optional[str], Optional[str]]:
        api_key = self.config.get("groq_api_key", "").strip()
        if not api_key:
            return raw_text, "Chiave API Groq non trovata"

        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        # Sequenza modelli: modello in cache se noto -> auto-discovery -> modelli prioritari
        models_to_try = []
        if self._cached_groq_model:
            models_to_try.append(self._cached_groq_model)

        discovered = self._discover_best_groq_model(api_key)
        for m in discovered:
            if m not in models_to_try:
                models_to_try.append(m)

        for m in GROQ_PREFERRED_MODELS:
            if m not in models_to_try:
                models_to_try.append(m)

        last_error = None
        for model in models_to_try:
            logger.info(f"Tentativo Groq LLM con modello: {model}")
            payload = {
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": raw_text}
                ],
                "temperature": 0.2,
                "max_tokens": max(1024, len(raw_text) * 2)
            }
            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=12)
                if resp.status_code == 200:
                    data = resp.json()
                    choices = data.get("choices", [])
                    if choices:
                        choice = choices[0]
                        message_obj = choice.get("message", {})
                        content = message_obj.get("content", "")
                        if content and content.strip():
                            self._cached_groq_model = model
                            logger.info(f"Groq LLM riuscito su modello: {model}")
                            return content.strip(), None
                else:
                    last_error = f"Groq {model} HTTP {resp.status_code}: {resp.text}"
                    logger.warning(last_error)
            except Exception as e:
                last_error = f"Errore connessione Groq {model}: {e}"
                logger.warning(last_error)

        return raw_text, last_error

    def _polish_gemini(self, raw_text: str, system_prompt: str) -> Tuple[Optional[str], Optional[str]]:
        api_key = self.config.get("gemini_api_key", "").strip()
        if not api_key:
            return raw_text, "Chiave API Gemini non trovata"

        model = self.config.get("gemini_model", "gemini-2.5-flash")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"parts": [{"text": raw_text}]}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 2048}
        }

        try:
            resp = requests.post(url, json=payload, timeout=12)
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts:
                        return parts[0].get("text", "").strip(), None
                return raw_text, "Risposta Gemini vuota"
            else:
                return raw_text, f"Gemini LLM HTTP {resp.status_code}: {resp.text}"
        except Exception as e:
            return raw_text, f"Errore rete Gemini LLM: {e}"

    def _polish_openai(self, raw_text: str, system_prompt: str) -> Tuple[Optional[str], Optional[str]]:
        api_key = self.config.get("openai_api_key", "").strip()
        if not api_key:
            return raw_text, "Chiave API OpenAI non trovata"

        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        model = self.config.get("openai_llm_model", "gpt-4o-mini")

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": raw_text}
            ],
            "temperature": 0.2,
            "max_tokens": 1024
        }

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=12)
            if resp.status_code == 200:
                data = resp.json()
                choices = data.get("choices", [])
                if choices:
                    content = choices[0].get("message", {}).get("content", "").strip()
                    if content:
                        return content, None
                return raw_text, "Risposta OpenAI vuota"
            else:
                return raw_text, f"OpenAI LLM HTTP {resp.status_code}: {resp.text}"
        except Exception as e:
            return raw_text, f"Errore rete OpenAI LLM: {e}"
