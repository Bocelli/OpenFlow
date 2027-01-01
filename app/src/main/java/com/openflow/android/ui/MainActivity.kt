package com.openflow.android.ui

import android.Manifest
import android.accessibilityservice.AccessibilityServiceInfo
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.view.WindowManager
import android.view.accessibility.AccessibilityManager
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowForward
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import com.openflow.android.data.ApiProvider
import com.openflow.android.data.PreferencesManager
import com.openflow.android.data.PromptPreset
import com.openflow.android.service.FlowAccessibilityService
import com.openflow.android.util.DeviceBrand
import com.openflow.android.util.PowerOptimizationHelper

// Banco di registrazione: grafite caldo, alluminio spento, un accento ambra.
val CanvasBg = Color(0xFF121110)
val CardBg = Color(0xFF1A1917)
val CardElevated = Color(0xFF232220)
val CardHighlight = Color(0xFF2E2B27)
val FieldBg = Color(0xFF151413)
val HairlineBorder = Color(0xFF2C2A27)
val HairlineBorderFocus = Color(0xFF3A3733)
val TextPrimary = Color(0xFFF2EFE9)
val TextSecondary = Color(0xFFB0AAA2)
val TextMuted = Color(0xFF857F77)
val Accent = Color(0xFFE8A45C)
val AccentContainer = Color(0xFF2A2118)
val OnAccent = Color(0xFF1E1408)
val Success = Color(0xFF7FB89A)
val Danger = Color(0xFFE5695F)

class MainActivity : ComponentActivity() {

    private lateinit var prefs: PreferencesManager
    private val resumeCount = mutableStateOf(0)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        prefs = PreferencesManager(this)

        setContent {
            OpenFlowTheme {
                var showOnboarding by remember { mutableStateOf(!prefs.hasCompletedOnboarding) }
                if (showOnboarding) {
                    OnboardingWizard(
                        prefs = prefs,
                        resumeTrigger = resumeCount.value,
                        onComplete = {
                            prefs.hasCompletedOnboarding = true
                            showOnboarding = false
                            if (FlowAccessibilityService.instance != null && !prefs.showOnlyWhenFocused) {
                                FlowAccessibilityService.instance?.triggerShowBubble()
                            }
                        }
                    )
                } else {
                    MainSettingsScreen(
                        prefs = prefs,
                        resumeTrigger = resumeCount.value,
                        onOpenOnboarding = { showOnboarding = true }
                    )
                }
            }
        }
    }

    override fun onResume() {
        super.onResume()
        resumeCount.value++
        if (isAccessibilityServiceEnabled(this) && FlowAccessibilityService.instance == null) {
            FlowAccessibilityService.restartAccessibilityServiceIfPermitted(this)
        }
    }
}

@Composable
fun OpenFlowTheme(content: @Composable () -> Unit) {
    val darkColors = darkColorScheme(
        background = CanvasBg,
        surface = CardBg,
        primary = TextPrimary,
        secondary = Accent,
        onBackground = TextPrimary,
        onSurface = TextPrimary
    )
    MaterialTheme(colorScheme = darkColors, content = content)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun MainSettingsScreen(
    prefs: PreferencesManager,
    resumeTrigger: Int = 0,
    onOpenOnboarding: () -> Unit = {}
) {
    val context = LocalContext.current
    val clipboard = remember { context.getSystemService(Context.CLIPBOARD_SERVICE) as? ClipboardManager }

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
    val currentBrand = remember { PowerOptimizationHelper.getDeviceBrand() }
    var showBatteryGuideDialog by remember { mutableStateOf(false) }

    var activeProvider by remember { mutableStateOf(prefs.activeProvider) }
    var openAiKey by remember { mutableStateOf(prefs.openAiKey) }
    var groqKey by remember { mutableStateOf(prefs.groqKey) }
    var geminiKey by remember { mutableStateOf(prefs.geminiKey) }
    var selectedLanguage by remember { mutableStateOf(prefs.language) }
    var activePreset by remember { mutableStateOf(prefs.activePreset) }
    var showOnlyWhenFocused by remember { mutableStateOf(prefs.showOnlyWhenFocused) }
    var stealthModeEnabled by remember { mutableStateOf(prefs.stealthModeEnabled) }
    var customVocabulary by remember { mutableStateOf(prefs.customVocabulary) }
    var hapticEnabled by remember { mutableStateOf(prefs.hapticFeedbackEnabled) }

    var notchOffsetY by remember { mutableStateOf(prefs.notchOffsetY) }

    var notchOffsetX by remember { mutableStateOf(prefs.notchOffsetX) }
    var isKeyVisible by remember { mutableStateOf(false) }
    var showHistoryVault by remember { mutableStateOf(false) }
    var showLogDumpSheet by remember { mutableStateOf(false) }
    var showUpdateSheet by remember { mutableStateOf(false) }
    var availableUpdate by remember { mutableStateOf<com.openflow.android.util.UpdateInfo?>(null) }

    LaunchedEffect(Unit) {
        val updateMgr = com.openflow.android.util.UpdateManager(context)
        val res = updateMgr.checkForUpdates()
        res.onSuccess { info ->
            if (info != null && info.isNewer) {
                availableUpdate = info
            }
        }
    }

    val micLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { isGranted ->
        hasMicPermission = isGranted
    }

    LaunchedEffect(resumeTrigger) {
        hasOverlayPermission = Settings.canDrawOverlays(context)
        hasAccessibilityPermission = isAccessibilityServiceEnabled(context)
        hasMicPermission = ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        isBatteryOptIgnored = PowerOptimizationHelper.isIgnoringBatteryOptimizations(context)
        if (FlowAccessibilityService.instance != null && !prefs.showOnlyWhenFocused) {
            FlowAccessibilityService.instance?.triggerShowBubble()
        }
    }

    Scaffold(
        containerColor = CanvasBg,
        topBar = {
            TopAppBar(
                title = {
                    Row(
                        modifier = Modifier.fillMaxWidth().padding(end = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Row(
                                modifier = Modifier.height(20.dp),
                                horizontalArrangement = Arrangement.spacedBy(3.dp),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Box(modifier = Modifier.width(3.dp).height(7.dp).clip(RoundedCornerShape(1.5.dp)).background(TextSecondary))
                                Box(modifier = Modifier.width(3.dp).height(13.dp).clip(RoundedCornerShape(1.5.dp)).background(TextSecondary))
                                Box(modifier = Modifier.width(3.dp).height(20.dp).clip(RoundedCornerShape(1.5.dp)).background(Accent))
                                Box(modifier = Modifier.width(3.dp).height(13.dp).clip(RoundedCornerShape(1.5.dp)).background(TextSecondary))
                                Box(modifier = Modifier.width(3.dp).height(7.dp).clip(RoundedCornerShape(1.5.dp)).background(TextSecondary))
                            }
                            Spacer(modifier = Modifier.width(12.dp))
                            Column {
                                Text(
                                    text = "OpenFlow",
                                    fontSize = 18.sp,
                                    fontWeight = FontWeight.SemiBold,
                                    color = TextPrimary
                                )
                                Text(
                                    text = "Dettatura vocale",
                                    fontSize = 11.sp,
                                    color = TextMuted
                                )
                            }
                        }

                        val isFullyConfigured = hasAccessibilityPermission && hasMicPermission && isBatteryOptIgnored
                        val statusColor = if (isFullyConfigured) Success else Accent

                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Box(modifier = Modifier.size(6.dp).clip(CircleShape).background(statusColor))
                            Spacer(modifier = Modifier.width(6.dp))
                            Text(
                                text = if (isFullyConfigured) "Pronto" else "Mancano permessi",
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Medium,
                                color = statusColor
                            )
                        }
                    }
                },
                actions = {
                    IconButton(onClick = { showHistoryVault = true }) {
                        Icon(
                            imageVector = Icons.Default.History,
                            contentDescription = "Cronologia",
                            tint = TextSecondary,
                            modifier = Modifier.size(22.dp)
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = CanvasBg)
            )
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(20.dp)
        ) {
            // Banner aggiornamento disponibile
            availableUpdate?.let { info ->
                item {
                    Surface(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { showUpdateSheet = true },
                        color = AccentContainer,
                        shape = RoundedCornerShape(12.dp),
                        border = androidx.compose.foundation.BorderStroke(1.dp, Accent.copy(alpha = 0.35f))
                    ) {
                        Row(
                            modifier = Modifier.padding(horizontal = 16.dp, vertical = 12.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Icon(
                                imageVector = Icons.Default.CloudDownload,
                                contentDescription = null,
                                tint = Accent,
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(modifier = Modifier.width(12.dp))
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = "Nuova versione v${info.versionName}",
                                    fontWeight = FontWeight.Medium,
                                    color = TextPrimary,
                                    fontSize = 14.sp
                                )
                                Text(
                                    text = "Tocca per scaricare e installare",
                                    color = TextSecondary,
                                    fontSize = 12.sp
                                )
                            }
                            Icon(
                                imageVector = Icons.AutoMirrored.Filled.ArrowForward,
                                contentDescription = null,
                                tint = Accent,
                                modifier = Modifier.size(16.dp)
                            )
                        }
                    }
                }
            }

            // 1. Action Card: Test Bolla & Trigger
            item {
                TactileCard(
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(16.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = "Bolla fluttuante",
                                fontWeight = FontWeight.Medium,
                                color = TextPrimary,
                                fontSize = 15.sp
                            )
                            Spacer(modifier = Modifier.height(2.dp))
                            Text(
                                text = if (FlowAccessibilityService.instance != null)
                                    "Servizio connesso. Tocca per mostrare la bolla."
                                else
                                    "Disconnesso. Tocca per riavviare il servizio.",
                                color = TextSecondary,
                                fontSize = 12.sp,
                                lineHeight = 16.sp
                            )
                        }
                        Spacer(modifier = Modifier.width(12.dp))

                        TactileButton(
                            text = "Mostra",
                            onClick = {
                                val service = FlowAccessibilityService.instance
                                if (service != null) {
                                    service.triggerShowBubble()
                                    Toast.makeText(context, "Bolla attiva a schermo", Toast.LENGTH_SHORT).show()
                                } else {
                                    val autoRestored = FlowAccessibilityService.restartAccessibilityServiceIfPermitted(context)
                                    if (autoRestored) {
                                        Toast.makeText(
                                            context,
                                            "OpenFlow ripristinato.",
                                            Toast.LENGTH_SHORT
                                        ).show()
                                    } else {
                                        Toast.makeText(
                                            context,
                                            "Riavvio servizio: disattiva e riattiva OpenFlow nelle impostazioni.",
                                            Toast.LENGTH_LONG
                                        ).show()
                                        val intent = Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS).apply {
                                            flags = Intent.FLAG_ACTIVITY_NEW_TASK
                                        }
                                        context.startActivity(intent)
                                    }
                                }
                            }
                        )
                    }
                }
            }

            // 2. Sezione Motore IA & Segmented Control
            item {
                SectionHeader(title = "Motore")
                Spacer(modifier = Modifier.height(8.dp))

                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(CardBg)
                        .border(1.dp, HairlineBorder, RoundedCornerShape(12.dp))
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(14.dp)
                ) {
                    // Modern Fluid Segmented Pill Bar
                    ProviderSegmentedBar(
                        selectedProvider = activeProvider,
                        onProviderSelected = { provider ->
                            activeProvider = provider
                            prefs.activeProvider = provider
                        }
                    )

                    // API Key Field with clean styling
                    val currentKey = when (activeProvider) {
                        ApiProvider.GROQ -> groqKey
                        ApiProvider.GEMINI -> geminiKey
                        ApiProvider.OPENAI -> openAiKey
                    }

                    OutlinedTextField(
                        value = currentKey,
                        onValueChange = { newValue ->
                            when (activeProvider) {
                                ApiProvider.GROQ -> {
                                    groqKey = newValue
                                    prefs.groqKey = newValue
                                }
                                ApiProvider.GEMINI -> {
                                    geminiKey = newValue
                                    prefs.geminiKey = newValue
                                }
                                ApiProvider.OPENAI -> {
                                    openAiKey = newValue
                                    prefs.openAiKey = newValue
                                }
                            }
                        },
                        label = { Text("Chiave API") },
                        placeholder = {
                            Text(
                                when (activeProvider) {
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
                                if (currentKey.isBlank() && clipboard != null && clipboard.hasPrimaryClip()) {
                                    Text(
                                        text = "Incolla",
                                        color = TextSecondary,
                                        fontSize = 11.sp,
                                        fontWeight = FontWeight.SemiBold,
                                        modifier = Modifier
                                            .clip(RoundedCornerShape(6.dp))
                                            .background(CardHighlight)
                                            .clickable {
                                                val clipData = clipboard.primaryClip
                                                if (clipData != null && clipData.itemCount > 0) {
                                                    val pasted = clipData.getItemAt(0).text?.toString()?.trim() ?: ""
                                                    if (pasted.isNotBlank()) {
                                                        when (activeProvider) {
                                                            ApiProvider.GROQ -> { groqKey = pasted; prefs.groqKey = pasted }
                                                            ApiProvider.GEMINI -> { geminiKey = pasted; prefs.geminiKey = pasted }
                                                            ApiProvider.OPENAI -> { openAiKey = pasted; prefs.openAiKey = pasted }
                                                        }
                                                        Toast.makeText(context, "Chiave incollata", Toast.LENGTH_SHORT).show()
                                                    }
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
                            focusedLabelColor = TextPrimary,
                            unfocusedLabelColor = TextSecondary,
                            cursorColor = TextPrimary
                        ),
                        shape = RoundedCornerShape(8.dp)
                    )

                    // Minimal metadata caption
                    val providerDesc = when (activeProvider) {
                        ApiProvider.GROQ -> "Gratis. Risposta in circa 200 ms con il chip LPU. Chiave su console.groq.com"
                        ApiProvider.GEMINI -> "Gratis con AI Studio. Trascrizione multimodale. Chiave su aistudio.google.com"
                        ApiProvider.OPENAI -> "A pagamento, circa 0,003 $ per dettatura. Chiave su platform.openai.com"
                    }
                    Text(text = providerDesc, fontSize = 12.sp, color = TextSecondary, lineHeight = 16.sp)

                    HorizontalDivider(color = HairlineBorder.copy(alpha = 0.6f), thickness = 1.dp)

                    // Lingua Dettatura
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Text(
                            text = "Lingua",
                            fontSize = 14.sp,
                            fontWeight = FontWeight.Medium,
                            color = TextPrimary
                        )

                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            val languages = listOf("it" to "IT", "en" to "EN", "auto" to "AUTO")
                            languages.forEach { (code, label) ->
                                val isSel = selectedLanguage == code
                                Box(
                                    modifier = Modifier
                                        .clip(RoundedCornerShape(6.dp))
                                        .background(if (isSel) AccentContainer else Color.Transparent)
                                        .border(1.dp, if (isSel) Accent else HairlineBorder, RoundedCornerShape(6.dp))
                                        .clickable {
                                            selectedLanguage = code
                                            prefs.language = code
                                        }
                                        .padding(horizontal = 10.dp, vertical = 5.dp),
                                    contentAlignment = Alignment.Center
                                ) {
                                    Text(
                                        text = label,
                                        fontSize = 12.sp,
                                        fontWeight = if (isSel) FontWeight.Medium else FontWeight.Normal,
                                        color = if (isSel) TextPrimary else TextSecondary
                                    )
                                }
                            }
                        }
                    }
                }
            }

            // 3. Stile di Scrittura & Preset
            item {
                SectionHeader(title = "Stile")
                Spacer(modifier = Modifier.height(8.dp))

                PresetSelector(
                    activePreset = activePreset,
                    onPresetSelected = { preset ->
                        activePreset = preset
                        prefs.activePreset = preset
                    }
                )
            }

            // 4. Permessi & Integrazione Sistema
            item {
                SectionHeader(title = "Permessi")
                Spacer(modifier = Modifier.height(8.dp))

                SystemStatusCard(
                    hasAccessibility = hasAccessibilityPermission,
                    hasMic = hasMicPermission,
                    hasOverlay = hasOverlayPermission,
                    isBatteryOptIgnored = isBatteryOptIgnored,
                    brand = currentBrand,
                    onOpenAccessibility = {
                        context.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
                    },
                    onRequestMic = { micLauncher.launch(Manifest.permission.RECORD_AUDIO) },
                    onRequestOverlay = {
                        val intent = Intent(
                            Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                            Uri.parse("package:${context.packageName}")
                        )
                        context.startActivity(intent)
                    },
                    onRequestBatteryOpt = {
                        PowerOptimizationHelper.requestIgnoreBatteryOptimizations(context)
                    },
                    onOpenBrandGuide = {
                        showBatteryGuideDialog = true
                    }
                )
            }

            // 5. Vocabolario Personalizzato (Glossary)
            item {
                SectionHeader(title = "Vocabolario")
                Spacer(modifier = Modifier.height(8.dp))

                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(CardBg)
                        .border(1.dp, HairlineBorder, RoundedCornerShape(12.dp))
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Text(
                        text = "Nomi, marchi e termini tecnici da non storpiare. Separati da virgola.",
                        fontSize = 12.sp,
                        color = TextSecondary,
                        lineHeight = 16.5.sp
                    )

                    OutlinedTextField(
                        value = customVocabulary,
                        onValueChange = {
                            customVocabulary = it
                            prefs.customVocabulary = it
                        },
                        placeholder = { Text("OpenFlow, Groq, Gemini, Ryzen...") },
                        modifier = Modifier.fillMaxWidth(),
                        maxLines = 4,
                        colors = OutlinedTextFieldDefaults.colors(
                            focusedBorderColor = HairlineBorderFocus,
                            unfocusedBorderColor = HairlineBorder,
                            focusedContainerColor = FieldBg,
                            unfocusedContainerColor = FieldBg,
                            cursorColor = TextPrimary
                        ),
                        shape = RoundedCornerShape(8.dp)
                    )

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(
                            text = "Passato a Whisper e al modello",
                            fontSize = 12.sp,
                            color = TextMuted
                        )
                        if (customVocabulary != PreferencesManager.DEFAULT_CUSTOM_VOCABULARY) {
                            Text(
                                text = "Ripristina",
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Medium,
                                color = Accent,
                                modifier = Modifier.clickable {
                                    val defaultVocab = PreferencesManager.DEFAULT_CUSTOM_VOCABULARY
                                    customVocabulary = defaultVocab
                                    prefs.customVocabulary = defaultVocab
                                }
                            )
                        }
                    }
                }
            }

            // 6. Opzioni Comportamento
            item {
                SectionHeader(title = "Bolla")
                Spacer(modifier = Modifier.height(8.dp))

                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(CardBg)
                        .border(1.dp, HairlineBorder, RoundedCornerShape(12.dp))
                        .padding(horizontal = 16.dp, vertical = 10.dp)
                ) {
                    SwitchSettingRow(
                        title = "Solo su campi di testo",
                        subtitle = "Nasconde la bolla se la tastiera non è attiva",
                        checked = showOnlyWhenFocused,
                        onCheckedChange = {
                            showOnlyWhenFocused = it
                            prefs.showOnlyWhenFocused = it
                            if (!it) {
                                FlowAccessibilityService.instance?.triggerShowBubble()
                            } else {
                                FlowAccessibilityService.instance?.triggerHideBubble()
                            }
                        }
                    )

                    HorizontalDivider(color = HairlineBorder.copy(alpha = 0.6f), thickness = 1.dp)

                    SwitchSettingRow(
                        title = "Modalità discreta",
                        subtitle = "Abbassa l'opacità dopo 3,5 s di pausa",
                        checked = stealthModeEnabled,
                        onCheckedChange = {
                            stealthModeEnabled = it
                            prefs.stealthModeEnabled = it
                        }
                    )

                    HorizontalDivider(color = HairlineBorder.copy(alpha = 0.6f), thickness = 1.dp)

                    SwitchSettingRow(
                        title = "Vibrazione",
                        subtitle = "Un tocco tattile all'avvio e al rilascio",
                        checked = hapticEnabled,
                        onCheckedChange = {
                            hapticEnabled = it
                            prefs.hapticFeedbackEnabled = it
                        }
                    )
                }
            }

            // Calibrazione Dynamic Island
            item {
                SectionHeader(title = "Calibrazione")
                Spacer(modifier = Modifier.height(8.dp))

                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(CardBg)
                        .border(1.dp, HairlineBorder, RoundedCornerShape(12.dp))
                        .padding(horizontal = 16.dp, vertical = 14.dp)
                ) {
                    Text(
                        text = "Allineamento verticale",
                        fontSize = 14.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = TextPrimary
                    )
                    Text(
                        text = "Offset Y: ${notchOffsetY.toInt()} dp",
                        fontSize = 12.sp,
                        color = TextSecondary
                    )
                    Spacer(modifier = Modifier.height(8.dp))
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        Button(
                            onClick = {
                                val newY = (notchOffsetY - 1f).coerceIn(-15f, 20f)
                                notchOffsetY = newY
                                prefs.notchOffsetY = newY
                                FlowAccessibilityService.instance?.updateNotchPosition()
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = CardElevated)
                        ) {
                            Text("Su (-1 dp)", color = TextPrimary, fontSize = 13.sp)
                        }
                        Button(
                            onClick = {
                                val newY = (notchOffsetY + 1f).coerceIn(-15f, 20f)
                                notchOffsetY = newY
                                prefs.notchOffsetY = newY
                                FlowAccessibilityService.instance?.updateNotchPosition()
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = CardElevated)
                        ) {
                            Text("Giù (+1 dp)", color = TextPrimary, fontSize = 13.sp)
                        }
                    }

                    Spacer(modifier = Modifier.height(12.dp))
                    HorizontalDivider(color = HairlineBorder.copy(alpha = 0.6f), thickness = 1.dp)
                    Spacer(modifier = Modifier.height(12.dp))

                    Text(
                        text = "Allineamento orizzontale",
                        fontSize = 14.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = TextPrimary
                    )
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(
                            text = "Offset X: ${notchOffsetX.toInt()} dp",
                            fontSize = 12.sp,
                            color = TextSecondary
                        )
                        Text(
                            text = if (notchOffsetX < -25f) "Angolo sinistro" else if (notchOffsetX > 25f) "Angolo destro" else "Centro",
                            fontSize = 11.sp,
                            color = if (notchOffsetX != 0f) Accent else TextMuted
                        )
                    }
                    Spacer(modifier = Modifier.height(8.dp))

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Button(
                            onClick = {
                                val detectedOffset = detectCameraPunchHoleOffsetX(context)
                                if (detectedOffset != null) {
                                    val rounded = kotlin.math.round(detectedOffset)
                                    notchOffsetX = rounded
                                    prefs.notchOffsetX = rounded
                                    FlowAccessibilityService.instance?.updateNotchPosition()
                                    Toast.makeText(context, "Allineato al foro (${rounded.toInt()} dp)", Toast.LENGTH_SHORT).show()
                                } else {
                                    Toast.makeText(context, "Foro fotocamera non rilevato via hardware. Usa i tasti manuali.", Toast.LENGTH_SHORT).show()
                                }
                            },
                            modifier = Modifier.weight(1.3f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = CardHighlight)
                        ) {
                            Text("Allinea al foro", color = TextPrimary, fontSize = 12.sp, fontWeight = FontWeight.Medium)
                        }

                        Button(
                            onClick = {
                                notchOffsetX = 0f
                                prefs.notchOffsetX = 0f
                                FlowAccessibilityService.instance?.updateNotchPosition()
                                Toast.makeText(context, "Ripristinato al centro (0 dp)", Toast.LENGTH_SHORT).show()
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = CardElevated)
                        ) {
                            Text("Centro", color = TextPrimary, fontSize = 12.sp)
                        }
                    }

                    Spacer(modifier = Modifier.height(8.dp))

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        Button(
                            onClick = {
                                val newX = (notchOffsetX - 10f).coerceIn(-250f, 250f)
                                notchOffsetX = newX
                                prefs.notchOffsetX = newX
                                FlowAccessibilityService.instance?.updateNotchPosition()
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = CardElevated)
                        ) {
                            Text("-10", color = TextPrimary, fontSize = 12.sp)
                        }
                        Button(
                            onClick = {
                                val newX = (notchOffsetX - 1f).coerceIn(-250f, 250f)
                                notchOffsetX = newX
                                prefs.notchOffsetX = newX
                                FlowAccessibilityService.instance?.updateNotchPosition()
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = CardElevated)
                        ) {
                            Text("-1", color = TextPrimary, fontSize = 12.sp)
                        }
                        Button(
                            onClick = {
                                val newX = (notchOffsetX + 1f).coerceIn(-250f, 250f)
                                notchOffsetX = newX
                                prefs.notchOffsetX = newX
                                FlowAccessibilityService.instance?.updateNotchPosition()
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = CardElevated)
                        ) {
                            Text("+1", color = TextPrimary, fontSize = 12.sp)
                        }
                        Button(
                            onClick = {
                                val newX = (notchOffsetX + 10f).coerceIn(-250f, 250f)
                                notchOffsetX = newX
                                prefs.notchOffsetX = newX
                                FlowAccessibilityService.instance?.updateNotchPosition()
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(8.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = CardElevated)
                        ) {
                            Text("+10", color = TextPrimary, fontSize = 12.sp)
                        }
                    }
                }
            }



            // 7. Strumenti & Guida
            item {
                SectionHeader(title = "Strumenti")
                Spacer(modifier = Modifier.height(8.dp))

                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(CardBg)
                        .border(1.dp, HairlineBorder, RoundedCornerShape(12.dp))
                        .padding(horizontal = 16.dp, vertical = 6.dp)
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { showHistoryVault = true }
                            .padding(vertical = 12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = "Cronologia",
                                fontWeight = FontWeight.Medium,
                                color = TextPrimary,
                                fontSize = 14.sp
                            )
                            Spacer(modifier = Modifier.height(2.dp))
                            Text(
                                text = "Ultimi 50 vocali salvati offline. Copia o elimina.",
                                color = TextSecondary,
                                fontSize = 12.sp
                            )
                        }
                        Icon(
                            imageVector = Icons.Default.History,
                            contentDescription = null,
                            tint = TextSecondary,
                            modifier = Modifier.size(18.dp)
                        )
                    }

                    HorizontalDivider(color = HairlineBorder.copy(alpha = 0.6f), thickness = 1.dp)

                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { onOpenOnboarding() }
                            .padding(vertical = 12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = "Configurazione guidata",
                                fontWeight = FontWeight.Medium,
                                color = TextPrimary,
                                fontSize = 14.sp
                            )
                            Spacer(modifier = Modifier.height(2.dp))
                            Text(
                                text = "Rivedi i passaggi e i gesti della bolla",
                                color = TextSecondary,
                                fontSize = 12.sp
                            )
                        }
                        Icon(
                            imageVector = Icons.AutoMirrored.Filled.ArrowForward,
                            contentDescription = null,
                            tint = TextSecondary,
                            modifier = Modifier.size(18.dp)
                        )
                    }

                    HorizontalDivider(color = HairlineBorder.copy(alpha = 0.6f), thickness = 1.dp)

                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { showLogDumpSheet = true }
                            .padding(vertical = 12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = "Diagnostica",
                                fontWeight = FontWeight.Medium,
                                color = TextPrimary,
                                fontSize = 14.sp
                            )
                            Spacer(modifier = Modifier.height(2.dp))
                            Text(
                                text = "Genera un report di sistema e logcat",
                                color = TextSecondary,
                                fontSize = 12.sp
                            )
                        }
                        Icon(
                            imageVector = Icons.Default.BugReport,
                            contentDescription = null,
                            tint = TextSecondary,
                            modifier = Modifier.size(18.dp)
                        )
                    }

                    HorizontalDivider(color = HairlineBorder.copy(alpha = 0.6f), thickness = 1.dp)

                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { showUpdateSheet = true }
                            .padding(vertical = 12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Text(
                                    text = "Aggiornamenti",
                                    fontWeight = FontWeight.Medium,
                                    color = TextPrimary,
                                    fontSize = 14.sp
                                )
                                if (availableUpdate != null) {
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text(
                                        text = "Nuova versione",
                                        color = Accent,
                                        fontSize = 11.sp,
                                        fontWeight = FontWeight.Medium
                                    )
                                }
                            }
                            Spacer(modifier = Modifier.height(2.dp))
                            Text(
                                text = "v${context.packageManager.getPackageInfo(context.packageName, 0).versionName ?: "1.1.1"} · Controlla release e scarica l'APK",
                                color = TextSecondary,
                                fontSize = 12.sp
                            )
                        }
                        Icon(
                            imageVector = Icons.Default.CloudDownload,
                            contentDescription = null,
                            tint = if (availableUpdate != null) Accent else TextSecondary,
                            modifier = Modifier.size(18.dp)
                        )
                    }
                }

                Spacer(modifier = Modifier.height(32.dp))
            }
        }

        if (showHistoryVault) {
            HistoryVaultSheet(onDismiss = { showHistoryVault = false })
        }

        if (showBatteryGuideDialog) {
            BatteryOptimizationGuideDialog(
                initialBrand = currentBrand,
                onDismiss = { showBatteryGuideDialog = false }
            )
        }

        if (showLogDumpSheet) {
            LogDumpSheet(
                prefs = prefs,
                onDismiss = { showLogDumpSheet = false }
            )
        }

        if (showUpdateSheet) {
            UpdateSheet(
                initialUpdateInfo = availableUpdate,
                onDismiss = { showUpdateSheet = false }
            )
        }
    }
}

// -------------------------------------------------------------
// Componenti UI Minimalisti & Anti-Slop (Swiss / Refactoring UI)
// -------------------------------------------------------------

@Composable
fun SectionHeader(title: String) {
    Text(
        text = title,
        color = TextSecondary,
        fontSize = 12.sp,
        fontWeight = FontWeight.Medium
    )
}

@Composable
fun TactileCard(
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit
) {
    Box(
        modifier = modifier
            .clip(RoundedCornerShape(12.dp))
            .background(CardBg)
            .border(1.dp, HairlineBorder, RoundedCornerShape(12.dp))
    ) {
        content()
    }
}

@Composable
fun TactileButton(
    text: String,
    onClick: () -> Unit
) {
    Box(
        modifier = Modifier
            .clip(RoundedCornerShape(8.dp))
            .background(CardElevated)
            .border(1.dp, HairlineBorderFocus, RoundedCornerShape(8.dp))
            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 8.dp),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = text,
            fontSize = 13.sp,
            fontWeight = FontWeight.Medium,
            color = TextPrimary
        )
    }
}

@Composable
fun ProviderSegmentedBar(
    selectedProvider: ApiProvider,
    onProviderSelected: (ApiProvider) -> Unit
) {
    val providers = listOf(
        Triple(ApiProvider.GROQ, "Groq", "Gratis"),
        Triple(ApiProvider.GEMINI, "Gemini", "Gratis"),
        Triple(ApiProvider.OPENAI, "OpenAI", "A pagamento")
    )
    val selectedIndex = providers.indexOfFirst { it.first == selectedProvider }.coerceAtLeast(0)

    BoxWithConstraints(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(8.dp))
            .background(FieldBg)
            .border(1.dp, HairlineBorder, RoundedCornerShape(8.dp))
            .padding(3.dp)
    ) {
        val tabWidth = maxWidth / providers.size
        val indicatorOffset by animateDpAsState(
            targetValue = tabWidth * selectedIndex,
            animationSpec = tween(160),
            label = "tab_slide"
        )

        Box(
            modifier = Modifier
                .offset(x = indicatorOffset)
                .width(tabWidth)
                .fillMaxHeight()
                .clip(RoundedCornerShape(6.dp))
                .background(CardElevated)
                .border(1.dp, HairlineBorderFocus, RoundedCornerShape(6.dp))
        )

        Row(modifier = Modifier.fillMaxWidth()) {
            providers.forEach { (provider, label, sub) ->
                val isSelected = provider == selectedProvider
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .clip(RoundedCornerShape(6.dp))
                        .clickable { onProviderSelected(provider) }
                        .padding(vertical = 8.dp),
                    contentAlignment = Alignment.Center
                ) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(
                            text = label,
                            fontSize = 13.sp,
                            fontWeight = if (isSelected) FontWeight.SemiBold else FontWeight.Normal,
                            color = if (isSelected) TextPrimary else TextSecondary
                        )
                        Text(
                            text = sub,
                            fontSize = 11.sp,
                            color = if (isSelected) Accent else TextMuted
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun PresetSelector(
    activePreset: PromptPreset,
    onPresetSelected: (PromptPreset) -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(CardBg)
            .border(1.dp, HairlineBorder, RoundedCornerShape(12.dp))
    ) {
        val presets = PromptPreset.values()
        presets.forEachIndexed { index, preset ->
            val isSelected = preset == activePreset
            val bgColor by animateColorAsState(
                targetValue = if (isSelected) CardElevated else Color.Transparent,
                animationSpec = tween(150),
                label = "preset_bg"
            )

            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(bgColor)
                    .clickable { onPresetSelected(preset) }
                    .padding(horizontal = 16.dp, vertical = 12.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Box(
                    modifier = Modifier
                        .size(6.dp)
                        .clip(CircleShape)
                        .background(if (isSelected) Accent else TextMuted.copy(alpha = 0.5f))
                )
                Spacer(modifier = Modifier.width(12.dp))
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = preset.title,
                        fontWeight = if (isSelected) FontWeight.SemiBold else FontWeight.Normal,
                        color = if (isSelected) TextPrimary else TextSecondary,
                        fontSize = 14.sp
                    )
                    Spacer(modifier = Modifier.height(2.dp))
                    Text(
                        text = preset.description,
                        color = if (isSelected) TextSecondary else TextMuted,
                        fontSize = 12.sp,
                        lineHeight = 16.sp
                    )
                }
                if (isSelected) {
                    Spacer(modifier = Modifier.width(8.dp))
                    Icon(
                        imageVector = Icons.Default.Check,
                        contentDescription = null,
                        tint = Accent,
                        modifier = Modifier.size(16.dp)
                    )
                }
            }

            if (index < presets.size - 1) {
                HorizontalDivider(color = HairlineBorder, thickness = 1.dp)
            }
        }
    }
}

@Composable
fun SystemStatusCard(
    hasAccessibility: Boolean,
    hasMic: Boolean,
    hasOverlay: Boolean,
    isBatteryOptIgnored: Boolean,
    brand: DeviceBrand,
    onOpenAccessibility: () -> Unit,
    onRequestMic: () -> Unit,
    onRequestOverlay: () -> Unit,
    onRequestBatteryOpt: () -> Unit,
    onOpenBrandGuide: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(CardBg)
            .border(1.dp, HairlineBorder, RoundedCornerShape(12.dp))
    ) {
        StatusRow(
            title = "Accessibilità",
            subtitle = "Legge i campi di testo e inserisce la trascrizione",
            isGranted = hasAccessibility,
            onClick = onOpenAccessibility
        )
        HorizontalDivider(color = HairlineBorder, thickness = 1.dp)
        StatusRow(
            title = "Microfono",
            subtitle = "Registra la voce",
            isGranted = hasMic,
            onClick = onRequestMic
        )
        HorizontalDivider(color = HairlineBorder, thickness = 1.dp)
        StatusRow(
            title = "Sovrapposizione",
            subtitle = "Mostra la bolla sopra le altre app",
            isGranted = hasOverlay,
            onClick = onRequestOverlay
        )
        HorizontalDivider(color = HairlineBorder, thickness = 1.dp)
        StatusRow(
            title = "Batteria",
            subtitle = "Evita che Android chiuda il servizio in standby",
            isGranted = isBatteryOptIgnored,
            onClick = onRequestBatteryOpt
        )
        HorizontalDivider(color = HairlineBorder, thickness = 1.dp)
        StatusRow(
            title = "Ottimizzazione ${brand.title.substringBefore(" (")}",
            subtitle = "Guida anti-chiusura per il tuo dispositivo",
            isGranted = false,
            actionText = "Apri guida",
            onClick = onOpenBrandGuide
        )
    }
}

@Composable
fun BatteryOptimizationGuideDialog(
    initialBrand: DeviceBrand,
    onDismiss: () -> Unit
) {
    val context = LocalContext.current
    var selectedBrand by remember { mutableStateOf(initialBrand) }
    val brands = DeviceBrand.values()

    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = CardBg,
        tonalElevation = 0.dp,
        titleContentColor = TextPrimary,
        textContentColor = TextSecondary,
        shape = RoundedCornerShape(16.dp),
        modifier = Modifier.border(1.dp, HairlineBorder, RoundedCornerShape(16.dp)),
        title = {
            Text(
                text = "Standby e chiusura forzata",
                fontSize = 17.sp,
                fontWeight = FontWeight.SemiBold,
                color = TextPrimary
            )
        },
        text = {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Text(
                    text = "Alcuni produttori chiudono le app in background anche con i permessi attivi. Ecco i passaggi per evitare blocchi.",
                    fontSize = 13.sp,
                    color = TextSecondary,
                    lineHeight = 18.sp
                )

                Text(
                    text = "Produttore",
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Medium,
                    color = TextSecondary
                )
                LazyRow(
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    items(brands) { b ->
                        val isSelected = b == selectedBrand
                        Box(
                            modifier = Modifier
                                .clip(RoundedCornerShape(8.dp))
                                .background(if (isSelected) AccentContainer else CardElevated)
                                .border(1.dp, if (isSelected) Accent else HairlineBorder, RoundedCornerShape(8.dp))
                                .clickable { selectedBrand = b }
                                .padding(horizontal = 10.dp, vertical = 6.dp)
                        ) {
                            Text(
                                text = b.title.substringBefore(" (").substringBefore(" /"),
                                fontSize = 12.sp,
                                fontWeight = if (isSelected) FontWeight.Medium else FontWeight.Normal,
                                color = if (isSelected) TextPrimary else TextSecondary
                            )
                        }
                    }
                }

                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(CardElevated)
                        .border(1.dp, HairlineBorder, RoundedCornerShape(12.dp))
                        .padding(12.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    Text(
                        text = selectedBrand.title,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.Medium,
                        color = TextPrimary
                    )
                    Text(
                        text = selectedBrand.summary,
                        fontSize = 12.sp,
                        color = TextSecondary,
                        lineHeight = 17.sp
                    )
                }

                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    selectedBrand.steps.forEach { step ->
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.Top
                        ) {
                            Box(
                                modifier = Modifier
                                    .padding(top = 7.dp)
                                    .size(4.dp)
                                    .clip(CircleShape)
                                    .background(Accent)
                            )
                            Spacer(modifier = Modifier.width(10.dp))
                            Text(
                                text = step.replace(Regex("^\\d+\\.\\s*"), ""),
                                fontSize = 12.sp,
                                color = TextPrimary,
                                lineHeight = 17.sp
                            )
                        }
                    }
                }

                Button(
                    onClick = {
                        PowerOptimizationHelper.openManufacturerSettings(context, selectedBrand)
                    },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(8.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Accent, contentColor = OnAccent)
                ) {
                    Text(
                        text = "Apri le impostazioni di sistema",
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold
                    )
                }

                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            val intent = Intent(Intent.ACTION_VIEW, Uri.parse(selectedBrand.guideUrl)).apply {
                                flags = Intent.FLAG_ACTIVITY_NEW_TASK
                            }
                            context.startActivity(intent)
                        },
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = "Guida DontKillMyApp",
                        fontSize = 12.sp,
                        color = Accent,
                        fontWeight = FontWeight.Medium
                    )
                }
            }
        },
        confirmButton = {
            TextButton(onClick = onDismiss) {
                Text("Chiudi", color = TextSecondary, fontWeight = FontWeight.Medium)
            }
        }
    )
}

@Composable
fun StatusRow(
    title: String,
    subtitle: String,
    isGranted: Boolean,
    actionText: String = "Attiva",
    onClick: () -> Unit
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(enabled = !isGranted) { onClick() }
            .padding(horizontal = 16.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(title, fontWeight = FontWeight.Medium, color = TextPrimary, fontSize = 14.sp)
            Spacer(modifier = Modifier.height(2.dp))
            Text(subtitle, color = TextSecondary, fontSize = 12.sp)
        }
        Spacer(modifier = Modifier.width(12.dp))
        if (isGranted) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(
                    modifier = Modifier
                        .size(6.dp)
                        .clip(CircleShape)
                        .background(Success)
                )
                Spacer(modifier = Modifier.width(6.dp))
                Text("Attivo", color = Success, fontSize = 12.sp, fontWeight = FontWeight.Medium)
            }
        } else {
            Box(
                modifier = Modifier
                    .clip(RoundedCornerShape(8.dp))
                    .background(CardElevated)
                    .border(1.dp, HairlineBorderFocus, RoundedCornerShape(8.dp))
                    .clickable { onClick() }
                    .padding(horizontal = 10.dp, vertical = 6.dp)
            ) {
                Text(actionText, fontSize = 12.sp, fontWeight = FontWeight.Medium, color = TextPrimary)
            }
        }
    }
}

@Composable
fun SwitchSettingRow(
    title: String,
    subtitle: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(title, fontWeight = FontWeight.Medium, color = TextPrimary, fontSize = 14.sp)
            Spacer(modifier = Modifier.height(2.dp))
            Text(subtitle, color = TextSecondary, fontSize = 12.sp)
        }
        Spacer(modifier = Modifier.width(12.dp))
        Switch(
            checked = checked,
            onCheckedChange = onCheckedChange,
            colors = SwitchDefaults.colors(
                checkedThumbColor = OnAccent,
                checkedTrackColor = Accent,
                checkedBorderColor = Accent,
                uncheckedThumbColor = TextMuted,
                uncheckedTrackColor = CardElevated,
                uncheckedBorderColor = HairlineBorderFocus
            )
        )
    }
}

internal fun isAccessibilityServiceEnabled(context: Context): Boolean {
    if (FlowAccessibilityService.instance != null) return true
    try {
        val enabledSetting = Settings.Secure.getString(
            context.contentResolver,
            Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES
        ) ?: ""
        if (enabledSetting.contains(context.packageName)) return true
    } catch (_: Exception) {}
    val am = context.getSystemService(Context.ACCESSIBILITY_SERVICE) as? AccessibilityManager ?: return false
    val enabledServices = am.getEnabledAccessibilityServiceList(AccessibilityServiceInfo.FEEDBACK_ALL_MASK)
    return enabledServices.any { it.resolveInfo.serviceInfo.packageName == context.packageName }
}

/**
 * Rileva tramite le API hardware di DisplayCutout (Android 11+) la posizione orizzontale
 * esatta del punch-hole della fotocamera frontale (Centro, Angolo Sinistro es. OnePlus/Oppo, o Destro).
 * Restituisce l'offset in DP rispetto al centro dello schermo.
 */
internal fun detectCameraPunchHoleOffsetX(context: Context): Float? {
    if (Build.VERSION.SDK_INT < Build.VERSION_CODES.R) return null
    return try {
        val wm = context.getSystemService(Context.WINDOW_SERVICE) as? WindowManager ?: return null
        val insets = wm.currentWindowMetrics.windowInsets
        val cutout = insets.displayCutout ?: return null
        val rects = cutout.boundingRects
        if (rects.isEmpty()) return null

        val dm = context.resources.displayMetrics
        val screenWidthPx = dm.widthPixels
        val screenCenterX = screenWidthPx / 2f

        val topCutout = rects.minByOrNull { it.top } ?: return null
        val cameraCenterX = topCutout.centerX()

        val offsetPx = cameraCenterX - screenCenterX
        val offsetDp = offsetPx / dm.density
        offsetDp
    } catch (_: Exception) {
        null
    }
}
