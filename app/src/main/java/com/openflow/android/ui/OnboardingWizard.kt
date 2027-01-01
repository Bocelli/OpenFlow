package com.openflow.android.ui

import android.Manifest
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.provider.Settings
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.*
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.ArrowForward
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import com.openflow.android.data.ApiProvider
import com.openflow.android.data.PreferencesManager
import com.openflow.android.util.PowerOptimizationHelper

/**
 * Percorso di onboarding guidato per OpenFlow.
 * Design coerente Swiss Minimalist / Modern Technical Dark:
 * - Canvas obsidian (#0C0D0F)
 * - Hairline borders (#23252E)
 * - Accenti smeraldo (#10B981)
 * - Zero bloat o elementi non funzionali
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun OnboardingWizard(
    prefs: PreferencesManager,
    resumeTrigger: Int = 0,
    onComplete: () -> Unit
) {
    val context = LocalContext.current
    var currentStep by remember { mutableIntStateOf(0) }
    val totalSteps = 4

    var hasMicPermission by remember {
        mutableStateOf(ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED)
    }
    var hasOverlayPermission by remember {
        mutableStateOf(Settings.canDrawOverlays(context))
    }
    var hasAccessibilityPermission by remember {
        mutableStateOf(isAccessibilityServiceEnabled(context))
    }
    var isBatteryOptIgnored by remember {
        mutableStateOf(PowerOptimizationHelper.isIgnoringBatteryOptimizations(context))
    }

    val micLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { isGranted ->
        hasMicPermission = isGranted
    }

    LaunchedEffect(resumeTrigger, currentStep) {
        hasOverlayPermission = Settings.canDrawOverlays(context)
        hasAccessibilityPermission = isAccessibilityServiceEnabled(context)
        hasMicPermission = ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        isBatteryOptIgnored = PowerOptimizationHelper.isIgnoringBatteryOptimizations(context)
    }

    Scaffold(
        containerColor = CanvasBg,
        topBar = {
            TopAppBar(
                title = {
                    Row(
                        modifier = Modifier.fillMaxWidth().padding(end = 16.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Text(
                            text = "Configurazione",
                            fontSize = 15.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = TextPrimary
                        )

                        Text(
                            text = "Passo ${currentStep + 1} di $totalSteps",
                            fontSize = 12.sp,
                            color = TextMuted,
                            fontWeight = FontWeight.Medium
                        )
                    }
                },
                navigationIcon = {
                    if (currentStep > 0) {
                        IconButton(onClick = { currentStep-- }) {
                            Icon(
                                imageVector = Icons.AutoMirrored.Filled.ArrowBack,
                                contentDescription = "Indietro",
                                tint = TextSecondary
                            )
                        }
                    }
                },
                actions = {
                    TextButton(onClick = { onComplete() }) {
                        Text("Salta", color = TextMuted, fontSize = 13.sp)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = CanvasBg)
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = 20.dp),
            verticalArrangement = Arrangement.SpaceBetween
        ) {
            // Hairline Progress Indicator
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 12.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                for (i in 0 until totalSteps) {
                    val isActive = i <= currentStep
                    Box(
                        modifier = Modifier
                            .weight(1f)
                            .height(3.dp)
                            .clip(RoundedCornerShape(1.5.dp))
                            .background(if (isActive) Accent else CardElevated)
                    )
                }
            }

            // Step Content Scrollable
            Box(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth()
            ) {
                AnimatedContent(
                    targetState = currentStep,
                    transitionSpec = {
                        fadeIn(animationSpec = tween(180)) togetherWith fadeOut(animationSpec = tween(120))
                    },
                    label = "onboarding_step"
                ) { step ->
                    when (step) {
                        0 -> OnboardingStepWelcome()
                        1 -> OnboardingStepEngine(prefs = prefs)
                        2 -> OnboardingStepPermissions(
                            hasAccessibility = hasAccessibilityPermission,
                            hasMic = hasMicPermission,
                            hasOverlay = hasOverlayPermission,
                            isBatteryOptIgnored = isBatteryOptIgnored,
                            onMicClick = { micLauncher.launch(Manifest.permission.RECORD_AUDIO) },
                            onAccessibilityClick = {
                                context.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
                            },
                            onOverlayClick = {
                                val intent = Intent(
                                    Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                                    Uri.parse("package:${context.packageName}")
                                )
                                context.startActivity(intent)
                            },
                            onBatteryOptClick = {
                                PowerOptimizationHelper.requestIgnoreBatteryOptimizations(context)
                            },
                            onBrandSettingsClick = {
                                PowerOptimizationHelper.openManufacturerSettings(context)
                            }
                        )
                        3 -> OnboardingStepVocabAndGestures(prefs = prefs)
                    }
                }
            }

            // Bottom Navigation CTA
            Column(modifier = Modifier.fillMaxWidth().padding(bottom = 24.dp)) {
                HorizontalDivider(color = HairlineBorder, thickness = 1.dp)
                Spacer(modifier = Modifier.height(16.dp))

                Button(
                    onClick = {
                        if (currentStep < totalSteps - 1) {
                            currentStep++
                        } else {
                            onComplete()
                        }
                    },
                    modifier = Modifier.fillMaxWidth().height(48.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Accent, contentColor = OnAccent),
                    shape = RoundedCornerShape(8.dp)
                ) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.Center
                    ) {
                        Text(
                            text = if (currentStep < totalSteps - 1) "Continua" else "Inizia a usare OpenFlow",
                            color = OnAccent,
                            fontSize = 14.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                        if (currentStep < totalSteps - 1) {
                            Spacer(modifier = Modifier.width(8.dp))
                            Icon(
                                imageVector = Icons.AutoMirrored.Filled.ArrowForward,
                                contentDescription = null,
                                tint = OnAccent,
                                modifier = Modifier.size(16.dp)
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun OnboardingStepWelcome() {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Spacer(modifier = Modifier.height(12.dp))

        // Marchio: cinque tacche, quella centrale ambra
        Row(
            modifier = Modifier.height(28.dp),
            horizontalArrangement = Arrangement.spacedBy(4.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Box(modifier = Modifier.width(4.dp).height(9.dp).clip(RoundedCornerShape(2.dp)).background(TextSecondary))
            Box(modifier = Modifier.width(4.dp).height(17.dp).clip(RoundedCornerShape(2.dp)).background(TextSecondary))
            Box(modifier = Modifier.width(4.dp).height(28.dp).clip(RoundedCornerShape(2.dp)).background(Accent))
            Box(modifier = Modifier.width(4.dp).height(17.dp).clip(RoundedCornerShape(2.dp)).background(TextSecondary))
            Box(modifier = Modifier.width(4.dp).height(9.dp).clip(RoundedCornerShape(2.dp)).background(TextSecondary))
        }

        Text(
            text = "Parla. Il testo è già pulito.",
            fontSize = 26.sp,
            fontWeight = FontWeight.SemiBold,
            color = TextPrimary,
            lineHeight = 32.sp
        )

        Text(
            text = "OpenFlow è un'alternativa open source a Wispr Flow. Colleghi le tue chiavi API, detti in qualsiasi app e il testo arriva ordinato, senza server di mezzo.",
            fontSize = 14.sp,
            color = TextSecondary,
            lineHeight = 21.sp
        )

        Spacer(modifier = Modifier.height(4.dp))

        FeaturePillarItem(
            icon = Icons.Default.VpnKey,
            title = "Le tue chiavi",
            description = "Nessun abbonamento. Colleghi Groq, Google AI Studio o OpenAI e paghi solo il consumo."
        )

        FeaturePillarItem(
            icon = Icons.Default.Shield,
            title = "Audio diretto al provider",
            description = "Nessun server OpenFlow in mezzo. Le chiamate partono dal telefono verso il provider ufficiale."
        )

        FeaturePillarItem(
            icon = Icons.Default.AutoFixHigh,
            title = "Testo sistemato",
            description = "Toglie le esitazioni, corregge i refusi e divide in paragrafi. Oppure lascia la trascrizione grezza."
        )

        Spacer(modifier = Modifier.height(12.dp))
    }
}

@Composable
private fun OnboardingStepEngine(prefs: PreferencesManager) {
    val context = LocalContext.current
    val clipboard = remember { context.getSystemService(Context.CLIPBOARD_SERVICE) as? ClipboardManager }

    var selectedProvider by remember { mutableStateOf(prefs.activeProvider) }
    var keyText by remember {
        mutableStateOf(
            when (selectedProvider) {
                ApiProvider.GROQ -> prefs.groqKey
                ApiProvider.GEMINI -> prefs.geminiKey
                ApiProvider.OPENAI -> prefs.openAiKey
            }
        )
    }
    var isKeyVisible by remember { mutableStateOf(false) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Spacer(modifier = Modifier.height(8.dp))

        Text(
            text = "Scegli il motore",
            fontSize = 22.sp,
            fontWeight = FontWeight.Bold,
            color = TextPrimary
        )

        Text(
            text = "Puoi cambiare provider o chiave dalle impostazioni, quando vuoi.",
            fontSize = 13.5.sp,
            color = TextSecondary,
            lineHeight = 19.sp
        )

        // Providers Cards
        val providers = listOf(
            Triple(ApiProvider.GROQ, "Groq", "Gratis. Risposta in circa 200 ms."),
            Triple(ApiProvider.GEMINI, "Gemini", "Gratis con Google AI Studio."),
            Triple(ApiProvider.OPENAI, "OpenAI", "A pagamento, circa 0,003 $ per dettatura.")
        )

        providers.forEach { (prov, name, desc) ->
            val isSelected = prov == selectedProvider
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(12.dp))
                    .background(if (isSelected) CardElevated else CardBg)
                    .border(
                        1.dp,
                        if (isSelected) HairlineBorderFocus else HairlineBorder,
                        RoundedCornerShape(12.dp)
                    )
                    .clickable {
                        selectedProvider = prov
                        prefs.activeProvider = prov
                        keyText = when (prov) {
                            ApiProvider.GROQ -> prefs.groqKey
                            ApiProvider.GEMINI -> prefs.geminiKey
                            ApiProvider.OPENAI -> prefs.openAiKey
                        }
                    }
                    .padding(14.dp)
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        modifier = Modifier
                            .size(8.dp)
                            .clip(CircleShape)
                            .background(if (isSelected) Accent else TextMuted.copy(alpha = 0.4f))
                    )
                    Spacer(modifier = Modifier.width(12.dp))
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = name,
                            fontWeight = if (isSelected) FontWeight.SemiBold else FontWeight.Normal,
                            color = if (isSelected) TextPrimary else TextSecondary,
                            fontSize = 14.sp
                        )
                        Spacer(modifier = Modifier.height(2.dp))
                        Text(text = desc, color = TextSecondary, fontSize = 12.sp)
                    }
                }
            }
        }

        // Key Input Field
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Chiave API",
                    fontSize = 12.sp,
                    color = TextSecondary,
                    fontWeight = FontWeight.Medium
                )

                // Direct Portal Link Button
                val portalUrl = when (selectedProvider) {
                    ApiProvider.GROQ -> "https://console.groq.com/keys"
                    ApiProvider.GEMINI -> "https://aistudio.google.com/app/apikey"
                    ApiProvider.OPENAI -> "https://platform.openai.com/api-keys"
                }

                Text(
                    text = "Ottieni la chiave",
                    color = Accent,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Medium,
                    modifier = Modifier.clickable {
                        val browserIntent = Intent(Intent.ACTION_VIEW, Uri.parse(portalUrl)).apply {
                            flags = Intent.FLAG_ACTIVITY_NEW_TASK
                        }
                        context.startActivity(browserIntent)
                    }
                )
            }

            OutlinedTextField(
                value = keyText,
                onValueChange = {
                    keyText = it
                    when (selectedProvider) {
                        ApiProvider.GROQ -> prefs.groqKey = it
                        ApiProvider.GEMINI -> prefs.geminiKey = it
                        ApiProvider.OPENAI -> prefs.openAiKey = it
                    }
                },
                placeholder = {
                    Text(
                        when (selectedProvider) {
                            ApiProvider.GROQ -> "gsk_..."
                            ApiProvider.GEMINI -> "AIzaSy..."
                            ApiProvider.OPENAI -> "sk-..."
                        }
                    )
                },
                modifier = Modifier.fillMaxWidth(),
                singleLine = true,
                visualTransformation = if (isKeyVisible) VisualTransformation.None else PasswordVisualTransformation(),
                trailingIcon = {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        if (keyText.isBlank() && clipboard != null && clipboard.hasPrimaryClip()) {
                            Text(
                                text = "Incolla",
                                color = TextSecondary,
                                fontSize = 11.sp,
                                fontWeight = FontWeight.SemiBold,
                                modifier = Modifier
                                    .clip(RoundedCornerShape(6.dp))
                                    .background(CardHighlight)
                                    .clickable {
                                        val clip = clipboard.primaryClip?.getItemAt(0)?.text?.toString()?.trim() ?: ""
                                        if (clip.isNotBlank()) {
                                            keyText = clip
                                            when (selectedProvider) {
                                                ApiProvider.GROQ -> prefs.groqKey = clip
                                                ApiProvider.GEMINI -> prefs.geminiKey = clip
                                                ApiProvider.OPENAI -> prefs.openAiKey = clip
                                            }
                                            Toast.makeText(context, "Chiave incollata", Toast.LENGTH_SHORT).show()
                                        }
                                    }
                                    .padding(horizontal = 8.dp, vertical = 4.dp)
                            )
                            Spacer(modifier = Modifier.width(4.dp))
                        }
                        IconButton(onClick = { isKeyVisible = !isKeyVisible }) {
                            Icon(
                                imageVector = if (isKeyVisible) Icons.Default.Visibility else Icons.Default.VisibilityOff,
                                contentDescription = null,
                                tint = TextSecondary,
                                modifier = Modifier.size(18.dp)
                            )
                        }
                    }
                },
                colors = OutlinedTextFieldDefaults.colors(
                    focusedBorderColor = HairlineBorderFocus,
                    unfocusedBorderColor = HairlineBorder,
                    focusedContainerColor = FieldBg,
                    unfocusedContainerColor = FieldBg,
                    cursorColor = TextPrimary
                ),
                shape = RoundedCornerShape(8.dp)
            )
        }

        Spacer(modifier = Modifier.height(16.dp))
    }
}

@Composable
private fun OnboardingStepPermissions(
    hasAccessibility: Boolean,
    hasMic: Boolean,
    hasOverlay: Boolean,
    isBatteryOptIgnored: Boolean,
    onMicClick: () -> Unit,
    onAccessibilityClick: () -> Unit,
    onOverlayClick: () -> Unit,
    onBatteryOptClick: () -> Unit,
    onBrandSettingsClick: () -> Unit
) {
    val brand = remember { PowerOptimizationHelper.getDeviceBrand() }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Spacer(modifier = Modifier.height(8.dp))

        Text(
            text = "Permessi",
            fontSize = 22.sp,
            fontWeight = FontWeight.Bold,
            color = TextPrimary
        )

        Text(
            text = "Servono per mostrare la bolla sopra le app e inserire il testo dove scrivi.",
            fontSize = 13.5.sp,
            color = TextSecondary,
            lineHeight = 19.sp
        )

        // Permission Items
        PermissionStepCard(
            title = "Accessibilità",
            description = "Legge il campo di testo attivo e inserisce la trascrizione.",
            isGranted = hasAccessibility,
            actionLabel = "Apri accessibilità",
            onClick = onAccessibilityClick
        )

        PermissionStepCard(
            title = "Microfono",
            description = "Registra la voce.",
            isGranted = hasMic,
            actionLabel = "Consenti microfono",
            onClick = onMicClick
        )

        PermissionStepCard(
            title = "Sovrapposizione",
            description = "Mostra la bolla sopra le altre app.",
            isGranted = hasOverlay,
            actionLabel = "Consenti overlay",
            onClick = onOverlayClick
        )

        PermissionStepCard(
            title = "Batteria",
            description = "Evita che Android chiuda il servizio in standby.",
            isGranted = isBatteryOptIgnored,
            actionLabel = "Consenti",
            onClick = onBatteryOptClick
        )

        PermissionStepCard(
            title = "Ottimizzazione ${brand.title.substringBefore(" (")}",
            description = brand.summary,
            isGranted = false,
            actionLabel = "Apri guida",
            onClick = onBrandSettingsClick
        )

        Spacer(modifier = Modifier.height(16.dp))
    }
}

@Composable
private fun OnboardingStepVocabAndGestures(prefs: PreferencesManager) {
    var vocabText by remember { mutableStateOf(prefs.customVocabulary) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Spacer(modifier = Modifier.height(8.dp))

        Text(
            text = "Vocabolario e gesti",
            fontSize = 22.sp,
            fontWeight = FontWeight.SemiBold,
            color = TextPrimary
        )

        Text(
            text = "Aggiungi nomi e termini che il modello non deve sbagliare.",
            fontSize = 14.sp,
            color = TextSecondary,
            lineHeight = 20.sp
        )

        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(
                text = "Glossario (separato da virgole)",
                fontSize = 12.sp,
                color = TextSecondary,
                fontWeight = FontWeight.Medium
            )

            OutlinedTextField(
                value = vocabText,
                onValueChange = {
                    vocabText = it
                    prefs.customVocabulary = it
                },
                placeholder = { Text("OpenFlow, Groq, Gemini, Ryzen...") },
                modifier = Modifier.fillMaxWidth(),
                maxLines = 3,
                colors = OutlinedTextFieldDefaults.colors(
                    focusedBorderColor = HairlineBorderFocus,
                    unfocusedBorderColor = HairlineBorder,
                    focusedContainerColor = FieldBg,
                    unfocusedContainerColor = FieldBg,
                    cursorColor = TextPrimary
                ),
                shape = RoundedCornerShape(8.dp)
            )

            Text(
                text = "Passato a Whisper e al modello.",
                fontSize = 12.sp,
                color = TextMuted
            )
        }

        HorizontalDivider(color = HairlineBorder, thickness = 1.dp)

        Text(
            text = "Gesti della bolla",
            fontSize = 12.sp,
            fontWeight = FontWeight.Medium,
            color = TextSecondary
        )

        GestureGuideCard(
            title = "Un tocco",
            description = "Avvia la registrazione; tocca di nuovo per finire e inserire il testo."
        )

        GestureGuideCard(
            title = "Doppio tocco",
            description = "Cambia stile: Naturale, Whisper diretto, Professionale, Elenchi, Prompt."
        )

        GestureGuideCard(
            title = "Trascina in basso",
            description = "Annulla la registrazione senza inviare nulla."
        )

        GestureGuideCard(
            title = "Modalità discreta",
            description = "Dopo 3,5 s di pausa la bolla abbassa l'opacità."
        )

        Spacer(modifier = Modifier.height(20.dp))
    }
}

@Composable
private fun FeaturePillarItem(icon: ImageVector, title: String, description: String) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp),
        verticalAlignment = Alignment.Top
    ) {
        Icon(
            imageVector = icon,
            contentDescription = null,
            tint = TextSecondary,
            modifier = Modifier
                .padding(top = 1.dp)
                .size(18.dp)
        )
        Spacer(modifier = Modifier.width(12.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(text = title, fontWeight = FontWeight.Medium, color = TextPrimary, fontSize = 14.sp)
            Spacer(modifier = Modifier.height(2.dp))
            Text(text = description, color = TextSecondary, fontSize = 12.5.sp, lineHeight = 18.sp)
        }
    }
}

@Composable
private fun PermissionStepCard(
    title: String,
    description: String,
    isGranted: Boolean,
    actionLabel: String,
    onClick: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(CardBg)
            .border(1.dp, HairlineBorder, RoundedCornerShape(12.dp))
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(text = title, fontWeight = FontWeight.Medium, color = TextPrimary, fontSize = 14.sp)
            if (isGranted) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(modifier = Modifier.size(6.dp).clip(CircleShape).background(Success))
                    Spacer(modifier = Modifier.width(6.dp))
                    Text("Attivo", color = Success, fontSize = 12.sp, fontWeight = FontWeight.Medium)
                }
            }
        }

        Text(text = description, color = TextSecondary, fontSize = 12.5.sp, lineHeight = 18.sp)

        if (!isGranted) {
            Button(
                onClick = onClick,
                modifier = Modifier.fillMaxWidth().height(40.dp),
                colors = ButtonDefaults.buttonColors(containerColor = CardElevated, contentColor = TextPrimary),
                shape = RoundedCornerShape(8.dp),
                border = androidx.compose.foundation.BorderStroke(1.dp, HairlineBorderFocus)
            ) {
                Text(text = actionLabel, fontSize = 13.sp, fontWeight = FontWeight.Medium)
            }
        }
    }
}

@Composable
private fun GestureGuideCard(title: String, description: String) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 2.dp),
        verticalAlignment = Alignment.Top
    ) {
        Box(
            modifier = Modifier
                .padding(top = 6.dp)
                .size(5.dp)
                .clip(CircleShape)
                .background(Accent)
        )
        Spacer(modifier = Modifier.width(12.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(text = title, fontWeight = FontWeight.Medium, color = TextPrimary, fontSize = 14.sp)
            Spacer(modifier = Modifier.height(2.dp))
            Text(text = description, color = TextSecondary, fontSize = 12.5.sp, lineHeight = 18.sp)
        }
    }
}
