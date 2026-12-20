# UI overlay is applied after extracting the preserved source archive.
from pathlib import Path
import re

root = Path("DeepSkyMobile/app/src/main")
main = root / "java/com/example/deepskymobile/MainActivity.kt"
src = main.read_text(encoding="utf-8")

def patch(old, new, label):
    global src
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one match, found {n}; refusing unsafe patch")
    src = src.replace(old, new, 1)

legacy_system_bars = """        window.setFlags(
            WindowManager.LayoutParams.FLAG_FULLSCREEN,
            WindowManager.LayoutParams.FLAG_FULLSCREEN
        )
        window.navigationBarColor = Color.rgb(8, 10, 18)
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_LAYOUT_STABLE
"""
current_system_bars = """        window.navigationBarColor = Color.rgb(8, 10, 18)
        window.statusBarColor = Color.rgb(8, 10, 18)
        applyImmersiveCameraUi()
"""
visible_system_bars = """        // Keep both Android system bars visible; remove the old immersive-camera call.
        window.clearFlags(
            WindowManager.LayoutParams.FLAG_FULLSCREEN or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS or
                WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS or
                WindowManager.LayoutParams.FLAG_TRANSLUCENT_NAVIGATION
        )
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_VISIBLE
        window.statusBarColor = Color.rgb(5, 8, 18)
        window.navigationBarColor = Color.rgb(5, 8, 18)
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.R) {
            window.setDecorFitsSystemWindows(true)
        }
"""
if src.count(legacy_system_bars) == 1:
    src = src.replace(legacy_system_bars, visible_system_bars, 1)
elif src.count(current_system_bars) == 1:
    src = src.replace(current_system_bars, visible_system_bars, 1)
    immersive_method = re.compile(
        r"(?ms)^    /\*\*\n     \* Keep the camera preview immersive.*?^    private fun applyImmersiveCameraUi\(\) \{.*?^    \}\n"
    )
    src, count = immersive_method.subn("""    /** Keep the status and navigation bars visible for the camera screen. */
    private fun applyImmersiveCameraUi() {
        window.clearFlags(
            WindowManager.LayoutParams.FLAG_FULLSCREEN or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS or
                WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS or
                WindowManager.LayoutParams.FLAG_TRANSLUCENT_NAVIGATION
        )
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_VISIBLE
        window.statusBarColor = Color.rgb(5, 8, 18)
        window.navigationBarColor = Color.rgb(5, 8, 18)
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.R) {
            window.setDecorFitsSystemWindows(true)
        }
    }
""", src)
    if count != 1:
        raise SystemExit(f"replace legacy immersive method: expected one match, found {count}")
else:
    raise SystemExit(
        f"restore system bars: expected legacy or current source block, found "
        f"{src.count(legacy_system_bars)} and {src.count(current_system_bars)}"
    )
patch("""        val root = FrameLayout(this).apply {
            setBackgroundColor(Color.BLACK)
        }
""", """        val root = FrameLayout(this).apply {
            setBackgroundColor(Color.rgb(5, 8, 18))
        }
""", "root background")

patch("""        root.addView(
            previewView,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )
""", """        // Keep the camera preview's native aspect ratio visible without center-cropping.
        // CameraX auto exposure remains enabled; no preview-darkening compensation is applied.
        previewView.scaleType = PreviewView.ScaleType.FIT_CENTER
        root.addView(
            previewView,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            ).apply {
                topMargin = dp(88)
                bottomMargin = dp(245)
                leftMargin = dp(8)
                rightMargin = dp(8)
            }
        )
""", "portrait preview layout")

patch("""        root.addView(gridOverlay, FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT
        ))
""", """        root.addView(gridOverlay, FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT
        ).apply {
            topMargin = dp(88)
            bottomMargin = dp(245)
            leftMargin = dp(8)
            rightMargin = dp(8)
        })
""", "portrait grid layout")

patch("""            setPadding(dp(18), dp(18), dp(14), dp(14))
            setBackgroundColor(0xE60B1220.toInt())
        }
""", """            setPadding(dp(16), dp(13), dp(12), dp(13))
            background = rounded(0xF20A1428.toInt(), 22f, 0xFF293B5B.toInt(), 1f)
            elevation = dp(10).toFloat()
        }
""", "top bar")
patch("""        val appMark = text("✳", 30f, 0xFF54DDF5.toInt(), true).apply {
            gravity = Gravity.CENTER
            background = rounded(0xFF14243B.toInt(), 14f)
        }
""", """        val appMark = ImageView(this).apply {
            setImageResource(R.drawable.ic_aperture_star)
            scaleType = ImageView.ScaleType.FIT_CENTER
            setPadding(dp(8), dp(8), dp(8), dp(8))
            background = rounded(0xFF111D35.toInt(), 15f, 0xFF34476C.toInt(), 1f)
            contentDescription = "Celestial Camera crescent moon and star logo"
        }
""", "header logo")
patch("""        titleColumn.addView(text("DEEPSKY", 21f, Color.WHITE, true))
        titleColumn.addView(text("COSMIC CAMERA", 10f, 0xFF54DDF5.toInt(), true))
""", """        titleColumn.addView(text("CELESTIAL CAMERA", 18f, Color.WHITE, true))
        titleColumn.addView(text("ASTROPHOTOGRAPHY CAMERA", 9f, 0xFF9A9BFF.toInt(), true))
""", "brand")
patch("""            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.TOP
            )
""", """            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.TOP
            ).apply { leftMargin = dp(10); rightMargin = dp(10); topMargin = dp(16) }
""", "header placement")
patch("""            background = rounded(0xD90B1220.toInt(), 14f, 0xFF31516A.toInt(), 1f)
""", """            background = rounded(0xE6101B31.toInt(), 15f, 0xFF34476C.toInt(), 1f)
            elevation = dp(6).toFloat()
""", "preview tools")
patch("""            setPadding(dp(12), dp(12), dp(12), dp(12))
            setBackgroundColor(0xEE0B1220.toInt())
        }
""", """            setPadding(dp(12), dp(12), dp(12), dp(10))
            background = rounded(0xF20A1224.toInt(), 23f, 0xFF293B5B.toInt(), 1f)
            elevation = dp(14).toFloat()
        }
""", "bottom panel")
patch("""            background = rounded(Color.TRANSPARENT, 60f, 0xFF54DDF5.toInt(), 3f)
            setPadding(dp(7), dp(7), dp(7), dp(7))
            setOnClickListener { capturePhoto() }
""", """            background = rounded(Color.TRANSPARENT, 60f, 0xFF9B91FF.toInt(), 2f)
            setPadding(dp(7), dp(7), dp(7), dp(7))
            elevation = dp(12).toFloat()
            setOnClickListener { capturePhoto() }
""", "shutter ring")
patch("""            background = rounded(0xFF54DDF5.toInt(), 50f, 0xFFB7F4FF.toInt(), 1f)
""", """            background = rounded(0xFF62DDF4.toInt(), 50f, 0xFFC6F4FF.toInt(), 1f)
""", "shutter core")
patch("""            background = rounded(color, 12f)
        }
        chip.addView(text(top, 19f, Color.WHITE, true).apply {
""", """            background = rounded(color, 14f, 0xFF304466.toInt(), 1f)
            elevation = dp(2).toFloat()
        }
        chip.addView(text(top, 17f, 0xFFF1F5FF.toInt(), true).apply {
""", "control chips")
patch("""        LinearLayout.LayoutParams(dp(88), dp(72)).apply {
""", """        LinearLayout.LayoutParams(dp(88), dp(76)).apply {
""", "chip size")

main.write_text(src, encoding="utf-8")

drawable = root / "res/drawable/ic_aperture_star.xml"
drawable.parent.mkdir(parents=True, exist_ok=True)
drawable.write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#0A1428" android:pathData="M54,4A50,50 0,1 0,54 104A50,50 0,1 0,54 4"/>
    <path android:strokeColor="#4CC9F0" android:strokeWidth="3" android:fillColor="@android:color/transparent" android:pathData="M54,15A39,39 0,1 0,54 93A39,39 0,1 0,54 15"/>
    <path android:fillColor="#4CC9F0" android:pathData="M54,22 L68,44 L86,54 L68,64 L54,86 L40,64 L22,54 L40,44 Z"/>
    <path android:fillColor="#F4F7FF" android:pathData="M54,39 L59,49 L70,54 L59,59 L54,70 L49,59 L38,54 L49,49 Z"/>
</vector>
""", encoding="utf-8")

manifest = root / "AndroidManifest.xml"
m = manifest.read_text(encoding="utf-8")
m = m.replace('android:icon="@mipmap/ic_launcher"', 'android:icon="@drawable/ic_aperture_star"')
m = m.replace('android:roundIcon="@mipmap/ic_launcher"', 'android:roundIcon="@drawable/ic_aperture_star"')

manifest.write_text(m, encoding="utf-8")

# Force portrait at runtime; this avoids depending on manifest formatting.
patch("""        super.onCreate(savedInstanceState)
""", """        super.onCreate(savedInstanceState)
        requestedOrientation = android.content.pm.ActivityInfo.SCREEN_ORIENTATION_PORTRAIT
        window.decorView.post {
            window.clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN or WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
            window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_VISIBLE
        }
""", "portrait orientation")

styles = root / "res/values/styles.xml"
s = styles.read_text(encoding="utf-8").replace("#05060D", "#050812").replace("#7DD6C9", "#70DDF4").replace("#080A12", "#050812")
styles.write_text(s, encoding="utf-8")

# Rebuild the lower camera dock to follow the supplied Deep Sky Camera-inspired mockup.
# Four primary controls stay visible; secondary capture options remain accessible in More.
main = root / "java/com/example/deepskymobile/MainActivity.kt"
src = main.read_text(encoding="utf-8")

old_scroller = """        val controlsScroller = HorizontalScrollView(this).apply {
            isHorizontalScrollBarEnabled = false
            clipToPadding = false
        }
"""
if src.count(old_scroller) != 1:
    raise SystemExit("controlsScroller anchor mismatch; refusing to alter camera source")

new_rows = """        val allCameraChips = listOf(
            filesChip, typeChip, exposureChip, isoChip, shutterChip,
            focusChip, flashChip, timerChip, burstChip, wbChip
        )
        fun detachChip(chip: LinearLayout) {
            (chip.parent as? ViewGroup)?.removeView(chip)
        }
        fun styleMainControl(chip: LinearLayout) {
            detachChip(chip)
            chip.orientation = LinearLayout.VERTICAL
            chip.gravity = Gravity.CENTER
            chip.setPadding(dp(4), dp(5), dp(4), dp(5))
            chip.background = rounded(0xF20C1423.toInt(), 12f, 0xFF29384E.toInt(), 1f)
            chip.elevation = dp(2).toFloat()
            (chip.getChildAt(0) as? TextView)?.apply {
                textSize = 10f
                setTextColor(0xFF9BA9BC.toInt())
                gravity = Gravity.CENTER
            }
            (chip.getChildAt(1) as? TextView)?.apply {
                textSize = 15f
                setTextColor(Color.WHITE)
                gravity = Gravity.CENTER
            }
        }

        fun makeSettingsRow(chips: List<LinearLayout>, heightDp: Int) {
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER
            }
            chips.forEach { chip ->
                styleMainControl(chip)
                row.addView(chip, LinearLayout.LayoutParams(
                    0, dp(heightDp), 1f
                ).apply {
                    marginStart = dp(2)
                    marginEnd = dp(2)
                })
            }
            bottomPanel.addView(row, LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(heightDp + 6)
            ))
        }

        // Two matching rows keep every capture setting directly accessible.
        // Existing camera chips and listeners are reused; no capture behavior is replaced.
        makeSettingsRow(listOf(isoChip, shutterChip, wbChip, focusChip, typeChip), 66)
        val burstSettingsChip = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            addView(text("BURST", 10f, 0xFF9BA9BC.toInt(), true).apply {
                gravity = Gravity.CENTER
            })
            addView(text("MODE", 15f, Color.WHITE, true).apply {
                gravity = Gravity.CENTER
            })
            setOnClickListener { burstChip.performClick() }
        }
        makeSettingsRow(listOf(filesChip, timerChip, exposureChip, burstSettingsChip), 66)
"""
if src.count(old_scroller) != 1:
    raise SystemExit("controls scroller count mismatch")
src = src.replace(old_scroller, """        val controlsScroller = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            clipToPadding = false
        }
""", 1)
old_rows = """        controlsScroller.addView(controlsRow)
        bottomPanel.addView(
            controlsScroller,
            LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                dp(98)
            )
        )
"""
if src.count(old_rows) != 1:
    raise SystemExit("controls row anchor mismatch")
src = src.replace(old_rows, new_rows, 1)

# Compact shutter dock and move the three camera modes to the bottom edge.
capture_anchor = """        val captureRow = FrameLayout(this).apply {
            layoutParams = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                dp(112)
            )
        }
"""
capture_new = """        val captureRow = FrameLayout(this).apply {
            layoutParams = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                dp(82)
            )
        }
"""
if src.count(capture_anchor) != 1:
    raise SystemExit("capture row sizing anchor mismatch")
src = src.replace(capture_anchor, capture_new, 1)
for old_dim, new_dim, label in [
    ("FrameLayout.LayoutParams(dp(88), dp(88), Gravity.CENTER)", "FrameLayout.LayoutParams(dp(68), dp(68), Gravity.CENTER)", "shutter"),
    ("FrameLayout.LayoutParams(dp(76), dp(62), Gravity.END or Gravity.CENTER_VERTICAL)", "FrameLayout.LayoutParams(dp(54), dp(54), Gravity.END or Gravity.CENTER_VERTICAL)", "thumbnail"),
    ("FrameLayout.LayoutParams(dp(90), dp(48), Gravity.START or Gravity.CENTER_VERTICAL)", "FrameLayout.LayoutParams(dp(66), dp(42), Gravity.START or Gravity.CENTER_VERTICAL)", "photo counter"),
]:
    if src.count(old_dim) != 1:
        raise SystemExit(f"{label} dimension anchor mismatch")
    src = src.replace(old_dim, new_dim, 1)

mode_anchor = """        bottomPanel.addView(captureRow)
        root.addView(
            bottomPanel,
"""
mode_replacement = """        bottomPanel.addView(captureRow)

        // Keep Burst and Grid functional while presenting a simple Photo/Grid/Burst strip.
        previewTools.removeView(gridButton)
        (burstChip.parent as? ViewGroup)?.removeView(burstChip)
        val modeStrip = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
            setPadding(dp(2), dp(3), dp(2), 0)
        }
        burstChip.orientation = LinearLayout.HORIZONTAL
        burstChip.gravity = Gravity.CENTER
        burstChip.setPadding(dp(8), 0, dp(8), 0)
        burstChip.background = rounded(0xFF111B2A.toInt(), 10f, 0xFF2C3B52.toInt(), 1f)
        modeStrip.addView(burstChip, LinearLayout.LayoutParams(0, dp(32), 1f).apply {
            marginEnd = dp(6)
        })
        gridButton.text = "GRID"
        gridButton.textSize = 10f
        gridButton.background = rounded(0xFF111B2A.toInt(), 10f, 0xFF2C3B52.toInt(), 1f)
        modeStrip.addView(gridButton, LinearLayout.LayoutParams(0, dp(32), 1f).apply {
            marginEnd = dp(6)
        })
        val photoMode = TextView(this).apply {
            text = "PHOTO"
            textSize = 10f
            setTextColor(0xFF071522.toInt())
            gravity = Gravity.CENTER
            background = rounded(0xFF62DDF4.toInt(), 10f)
        }
        modeStrip.addView(photoMode, LinearLayout.LayoutParams(0, dp(32), 1f))
        bottomPanel.addView(modeStrip, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(36)
        ))
        root.addView(
            bottomPanel,
"""
if src.count(mode_anchor) != 1:
    raise SystemExit("mode strip insertion anchor mismatch")
src = src.replace(mode_anchor, mode_replacement, 1)
# Keep the existing burst control available in the mode strip; no click listener is replaced.
src = src.replace("bottomMargin = dp(301)", "bottomMargin = dp(245)")
src = src.replace("bottomMargin = dp(252)", "bottomMargin = dp(245)")
main.write_text(src, encoding="utf-8")

# Align preview and guide to the actual height of the redesigned bottom dock.
src = src.replace("bottomMargin = dp(226)", "bottomMargin = dp(245)")
src = src.replace("bottomMargin = dp(252)", "bottomMargin = dp(245)")
main.write_text(src, encoding="utf-8")

# Keep the two system bars visible and the activity portrait-first.
orientation_line = "        super.onCreate(savedInstanceState)\n"
if src.count(orientation_line) != 1:
    raise SystemExit("onCreate orientation anchor mismatch")
# Portrait is already enforced by the earlier overlay stage.

# Deep Sky Mobile brand mark based on the supplied D/orbit/star reference.
# Use one shared vector asset for the app launcher and the in-app header.
drawable = root / "res/drawable/ic_aperture_star.xml"
drawable.parent.mkdir(parents=True, exist_ok=True)
drawable.write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#07101F" android:pathData="M0,0h108v108h-108z"/>
    <!-- Outer D silhouette, split into restrained color segments to suggest the reference gradient. -->
    <path android:fillColor="@android:color/transparent" android:strokeColor="#28CDEB" android:strokeWidth="7" android:strokeLineCap="square" android:pathData="M19,14 H55 C79,14 96,31 96,54 C96,77 79,94 55,94 H19 V67"/>
    <path android:fillColor="@android:color/transparent" android:strokeColor="#557CEB" android:strokeWidth="7" android:strokeLineCap="square" android:pathData="M19,67 C25,83 39,94 55,94"/>
    <path android:fillColor="@android:color/transparent" android:strokeColor="#8249E9" android:strokeWidth="7" android:strokeLineCap="square" android:pathData="M19,67 V94 H55"/>
    <!-- Inner orbital sweep. -->
    <path android:fillColor="@android:color/transparent" android:strokeColor="#3CB9EE" android:strokeWidth="6" android:strokeLineCap="round" android:pathData="M70,30 C55,21 35,28 30,44 C24,62 37,78 54,79"/>
    <path android:fillColor="@android:color/transparent" android:strokeColor="#7161F0" android:strokeWidth="6" android:strokeLineCap="round" android:pathData="M54,79 C69,79 81,67 80,53 C79,43 73,36 64,33"/>
    <path android:fillColor="#F5B92F" android:pathData="M54,38 C57,48 59,51 71,54 C59,57 57,60 54,71 C51,60 49,57 37,54 C49,51 51,48 54,38 Z"/>
</vector>
""", encoding="utf-8")

manifest = root / "AndroidManifest.xml"
m = manifest.read_text(encoding="utf-8")
m = m.replace('android:icon="@mipmap/ic_launcher"', 'android:icon="@drawable/ic_aperture_star"')
m = m.replace('android:roundIcon="@mipmap/ic_launcher"', 'android:roundIcon="@drawable/ic_aperture_star"')
manifest.write_text(m, encoding="utf-8")

# Final system-bar guard: re-show both Android bars after focus/resume, overriding any
# immersive flags restored by the original camera activity.
main = root / "java/com/example/deepskymobile/MainActivity.kt"
src = main.read_text(encoding="utf-8")
bar_guard = """
    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) {
            window.clearFlags(
                WindowManager.LayoutParams.FLAG_FULLSCREEN or
                    WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS or
                    WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS or
                    WindowManager.LayoutParams.FLAG_TRANSLUCENT_NAVIGATION
            )
            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.R) {
                window.insetsController?.show(
                    android.view.WindowInsets.Type.statusBars() or
                        android.view.WindowInsets.Type.navigationBars()
                )
                window.insetsController?.systemBarsBehavior =
                    android.view.WindowInsetsController.BEHAVIOR_DEFAULT
                window.setDecorFitsSystemWindows(true)
            } else {
                @Suppress("DEPRECATION")
                window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_VISIBLE
            }
            window.statusBarColor = Color.rgb(5, 8, 18)
            window.navigationBarColor = Color.rgb(5, 8, 18)
        }
    }

"""
if "override fun onWindowFocusChanged(hasFocus: Boolean)" not in src:
    class_anchor = "    override fun onCreate(savedInstanceState: Bundle?) {"
    if src.count(class_anchor) != 1:
        raise SystemExit("MainActivity onCreate member anchor mismatch; refusing unsafe lifecycle patch")
    src = src.replace(class_anchor, bar_guard + class_anchor, 1)

# Make the FORMAT chip display the active output format, not a generic label.
# The picker remains descriptive; the compact chip uses concise gallery-facing names.
format_display_patch = '''
        val filesChip = makeChip("FORMAT", "JPEG", 0xFF14243B.toInt())
        formatValueView = filesChip.getChildAt(1) as TextView
        formatValueView.text = when {
            rawOnlyEnabled -> "DNG ONLY"
            rawCaptureEnabled -> "DNG + JPG"
            else -> "JPEG"
        }
'''
format_display_replacement = '''
        val filesChip = makeChip("FORMAT", "JPEG", 0xFF14243B.toInt())
        formatValueView = filesChip.getChildAt(1) as TextView
        formatValueView.text = when {
            rawOnlyEnabled -> "DNG ONLY"
            rawCaptureEnabled -> "DNG + JPG"
            else -> "JPEG"
        }
'''
# Replace only the initial chip block if the upstream source still matches.
old_format_chip = '''        val filesChip = makeChip("FORMAT", "JPEG", 0xFF14243B.toInt())
        formatValueView = filesChip.getChildAt(1) as TextView
        filesChip.setOnClickListener { showFormatPicker(it) }
'''
new_format_chip = '''        val filesChip = makeChip("FORMAT", "JPEG", 0xFF14243B.toInt())
        formatValueView = filesChip.getChildAt(1) as TextView
        formatValueView.text = when {
            rawOnlyEnabled -> "DNG ONLY"
            rawCaptureEnabled -> "DNG + JPG"
            else -> "JPEG"
        }
        filesChip.setOnClickListener { showFormatPicker(it) }
'''
if src.count(old_format_chip) == 1:
    src = src.replace(old_format_chip, new_format_chip, 1)
elif src.count(new_format_chip) != 1:
    raise SystemExit("FORMAT chip source anchor mismatch; refusing unsafe format-label patch")

# Normalize any known RAW labels to the user-facing DNG wording.
# The upstream Kotlin may already contain either legacy or current wording.
for old_label, new_label in [
    ('formatValueView.text = "RAW+JPG"', 'formatValueView.text = "DNG + JPG"'),
    ('formatValueView.text = "RAW ONLY · DNG"', 'formatValueView.text = "DNG ONLY"'),
    ('formatValueView.text = "RAW ONLY"', 'formatValueView.text = "DNG ONLY"'),
]:
    src = src.replace(old_label, new_label)


# Keep the guard in onWindowFocusChanged and the existing onCreate path.
# Avoid adding or patching onResume because the source ZIP varies in lifecycle layout.
main.write_text(src, encoding="utf-8")

# Apply the selected warm lunar identity after all legacy UI overlay edits.
# Keep camera logic untouched; this section changes only branding and theme colors.
brand_palette = {
    "0xFF54DDF5": "0xFFF2B24B", "0xFFB7F4FF": "0xFFFFE0A0",
    "0xFF62DDF4": "0xFFEFA63A", "0xFFC6F4FF": "0xFFFFE6B5",
    "0xFF9B91FF": "0xFFD58B3A", "0xFF9A9BFF": "0xFFE0B16A",
    "0xFFF1F5FF": "0xFFFFF3DC", "0xFFF4F7FC": "0xFFFFF3DC",
    "0xFFF4F7FF": "0xFFFFF3DC", "0xFF9BA9BC": "0xFFA9A39A",
    "0xFFAAB8CC": "0xFFC8BCA8", "0xFF8EA7C8": "0xFFD4B47A",
    "0xFF293B5B": "0xFF4A3A29", "0xFF34476C": "0xFF5A452A",
    "0xFF304466": "0xFF4A3A29", "0xFF29384E": "0xFF493A29",
    "0xFF2C3B52": "0xFF493A29", "0xFF111D35": "0xFF14120F",
    "0xFF111B2A": "0xFF17140F", "0xFF0C1423": "0xFF14120F",
    "0xFF0A1428": "0xFF090A0D", "0xFF0A1224": "0xFF101116",
    "0xFF071522": "0xFF17120A", "0xFF050812": "0xFF08090D",
    "Color.rgb(5, 8, 18)": "Color.rgb(8, 9, 13)",
    "#050812": "#08090D", "#05060D": "#08090D", "#080A12": "#08090D",
    "#7DD6C9": "#EFA63A"
}
for old_color, new_color in brand_palette.items():
    src = src.replace(old_color, new_color)
src = src.replace("R.drawable.ic_aperture_star", "R.drawable.deepsky_moon")
main.write_text(src, encoding="utf-8")

moon_logo = root / "res/drawable/deepsky_moon.xml"
moon_logo.parent.mkdir(parents=True, exist_ok=True)
moon_logo.write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#080B15" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#111727"
        android:strokeColor="#858585" android:strokeWidth="0.8"
        android:pathData="M54,7 C80,7 101,28 101,54 C101,80 80,101 54,101 C28,101 7,80 7,54 C7,28 28,7 54,7 Z"/>
    <path android:fillColor="#FFC66D"
        android:pathData="M64,14 C40,13 22,31 19,52 C15,76 33,96 56,97 C74,98 89,87 96,71 C85,85 71,90 57,87 C39,84 27,69 27,51 C27,32 42,17 64,14 Z"/>
    <path android:fillColor="#FF9A2E"
        android:pathData="M27,57 C29,76 44,90 62,90 C76,90 88,82 96,71 C89,88 74,97 57,97 C34,97 17,79 17,57 C17,52 18,47 20,43 C19,57 24,73 36,82 C33,75 29,66 27,57 Z"/>
    <path android:fillColor="#FFF4E3"
        android:pathData="M57,29 C60,43 62,46 77,50 C62,54 60,57 57,72 C54,57 51,54 37,50 C51,46 54,43 57,29 Z"/>
    <path android:fillColor="#FFE4B8"
        android:pathData="M81,18 C82,21 83,22 86,23 C83,24 82,25 81,28 C80,25 79,24 76,23 C79,22 80,21 81,18 Z"/>
    <path android:fillColor="#FFE4B8"
        android:pathData="M91,34 C92,37 93,38 96,39 C93,40 92,41 91,44 C90,41 89,40 86,39 C89,38 90,37 91,34 Z"/>
    <path android:fillColor="#FFE4B8"
        android:pathData="M83,65 C84,68 85,69 88,70 C85,71 84,72 83,75 C82,72 81,71 78,70 C81,69 82,68 83,65 Z"/>
    <path android:fillColor="#FFE4B8"
        android:pathData="M93,83 C94,86 95,87 98,88 C95,89 94,90 93,93 C92,90 91,89 88,88 C91,87 92,86 93,83 Z"/>
</vector>
""", encoding="utf-8")

manifest = root / "AndroidManifest.xml"
manifest_text = manifest.read_text(encoding="utf-8")
manifest_text = manifest_text.replace('@drawable/ic_aperture_star', '@drawable/deepsky_moon')
manifest_text = manifest_text.replace('@mipmap/ic_launcher', '@drawable/deepsky_moon')
manifest.write_text(manifest_text, encoding="utf-8")

for values_file in (root / "res/values").glob("*.xml"):
    xml = values_file.read_text(encoding="utf-8")
    for old_color, new_color in {
        "#050812": "#08090D", "#05060D": "#08090D", "#080A12": "#08090D",
        "#54DDF5": "#F2B24B", "#B7F4FF": "#FFE0A0", "#62DDF4": "#EFA63A",
        "#C6F4FF": "#FFE6B5", "#9B91FF": "#D58B3A", "#9A9BFF": "#E0B16A",
        "#7DD6C9": "#EFA63A", "#293B5B": "#4A3A29", "#34476C": "#5A452A",
        "#111D35": "#14120F", "#111B2A": "#17140F", "#0C1423": "#14120F",
        "#0A1428": "#090A0D", "#0A1224": "#101116"
    }.items():
        xml = xml.replace(old_color, new_color)
    values_file.write_text(xml, encoding="utf-8")

print("Applied Celestial Camera golden crescent branding and warm charcoal/amber theme.")


print("Applied Celestial Camera crescent-moon and star mark to launcher and camera header.")


# Apply the selected public app name without changing package IDs or camera functionality.
manifest = root / "AndroidManifest.xml"
manifest_text = manifest.read_text(encoding="utf-8")
manifest_text, label_count = re.subn(r'android:label="[^"]*"', 'android:label="CELESTIAL CAMERA"', manifest_text, count=1)
if label_count == 0:
    raise SystemExit("AndroidManifest application label not found; refusing to leave old app name.")
manifest.write_text(manifest_text, encoding="utf-8")

# Keep resource-based labels consistent when present.
for strings_file in (root / "res/values").glob("strings.xml"):
    xml = strings_file.read_text(encoding="utf-8")
    xml = re.sub(r'(<string\s+name="app_name"[^>]*>).*?(</string>)', r'\1CELESTIAL CAMERA\2', xml, count=1, flags=re.DOTALL)
    strings_file.write_text(xml, encoding="utf-8")


# Camera2 sensor diagnostics for analog-gain investigation (read-only; no capture behavior changes).
main = root / "java/com/example/deepskymobile/MainActivity.kt"
src = main.read_text(encoding="utf-8")

diag_button_anchor = """        topBar.addView(eyeButton)

        val menuButton = text("⋮", 32f, Color.WHITE, true).apply {
"""
diag_button_replacement = """        topBar.addView(eyeButton)

        val sensorInfoButton = text("ⓘ", 22f, 0xFFFFE4B8.toInt(), true).apply {
            gravity = Gravity.CENTER
            setPadding(dp(9), dp(5), dp(9), dp(5))
            contentDescription = "Sensor diagnostics"
            setOnClickListener { showSensorDiagnostics() }
        }
        topBar.addView(sensorInfoButton)

        val menuButton = text("⋮", 32f, Color.WHITE, true).apply {
"""
if src.count(diag_button_anchor) != 1:
    raise SystemExit("Sensor diagnostics button anchor mismatch; refusing unsafe patch")
src = src.replace(diag_button_anchor, diag_button_replacement, 1)

diag_method_anchor = """    private fun startCamera() {
"""
diag_method = '''
    @OptIn(ExperimentalCamera2Interop::class)
    private fun showSensorDiagnostics() {
        val activeCamera = camera
        if (activeCamera == null) {
            Toast.makeText(this, "Kamera belum siap.", Toast.LENGTH_SHORT).show()
            return
        }

        val details = try {
            val cameraId = Camera2CameraInfo.from(activeCamera.cameraInfo).cameraId
            val manager = getSystemService(android.content.Context.CAMERA_SERVICE) as android.hardware.camera2.CameraManager
            val characteristics = manager.getCameraCharacteristics(cameraId)
            val isoRange = characteristics.get(CameraCharacteristics.SENSOR_INFO_SENSITIVITY_RANGE)
            val maxAnalog = characteristics.get(CameraCharacteristics.SENSOR_MAX_ANALOG_SENSITIVITY)
            val exposureRange = characteristics.get(CameraCharacteristics.SENSOR_INFO_EXPOSURE_TIME_RANGE)
            val capabilities = characteristics.get(CameraCharacteristics.REQUEST_AVAILABLE_CAPABILITIES)
            val rawSupported = capabilities?.contains(CameraCharacteristics.REQUEST_AVAILABLE_CAPABILITIES_RAW) == true
            val pixelArray = characteristics.get(CameraCharacteristics.SENSOR_INFO_PIXEL_ARRAY_SIZE)
            val activeArray = characteristics.get(CameraCharacteristics.SENSOR_INFO_ACTIVE_ARRAY_SIZE)
            val cfa = characteristics.get(CameraCharacteristics.SENSOR_INFO_COLOR_FILTER_ARRANGEMENT)
            val hardwareLevel = characteristics.get(CameraCharacteristics.INFO_SUPPORTED_HARDWARE_LEVEL)
            val whiteLevel = characteristics.get(CameraCharacteristics.SENSOR_INFO_WHITE_LEVEL)
            val allCameraIds = manager.cameraIdList.joinToString(", ")
            listOf(
                "CELESTIAL CAMERA · SENSOR DIAGNOSTICS",
                "",
                "Selected camera ID: " + cameraId,
                "Available camera IDs: " + allCameraIds,
                "Lens facing: " + characteristics.get(CameraCharacteristics.LENS_FACING),
                "Hardware level: " + hardwareLevel,
                "",
                "ISO sensitivity range: " + isoRange,
                "Maximum analog sensitivity: " + (maxAnalog ?: "NOT REPORTED BY HAL"),
                "Manual ISO currently selected: " + (if (manualIso > 0) manualIso else "AUTO"),
                "Last sensor ISO recorded by app: " + (if (lastSensorIso > 0) lastSensorIso else "NOT RECORDED"),
                "Last sensor exposure: " + (if (lastSensorExposureNs > 0L) (lastSensorExposureNs / 1_000_000).toString() + " ms" else "NOT RECORDED"),
                "",
                "Exposure-time range: " + exposureRange,
                "RAW capability: " + rawSupported,
                "Pixel array: " + pixelArray,
                "Active array: " + activeArray,
                "Color filter arrangement: " + cfa,
                "Sensor white level: " + whiteLevel,
                "",
                "INTERPRETATION",
                "• Maximum analog sensitivity is the HAL-reported analog-gain ceiling, not a promise that every higher requested ISO is analog.",
                "• ISO values above this ceiling may involve digital gain or vendor processing.",
                "• This panel reads camera metadata only. It does not force gain, alter DNG pixels, or change capture settings.",
                "• Actual capture-result ISO and DNG metadata must be checked separately."
            ).joinToString("\\n")
        } catch (error: Exception) {
            "Sensor diagnostics unavailable: " + error.javaClass.simpleName + ": " + error.message
        }

        val content = TextView(this).apply {
            text = details
            textSize = 13f
            setTextColor(0xFFFFF3DC.toInt())
            setPadding(dp(18), dp(18), dp(18), dp(18))
            setTextIsSelectable(true)
            setLineSpacing(dp(3).toFloat(), 1f)
        }
        val scroll = ScrollView(this).apply {
            setBackgroundColor(0xFF101116.toInt())
            addView(content)
        }
        val dialog = Dialog(this)
        dialog.setTitle("Sensor diagnostics")
        dialog.setContentView(scroll)
        dialog.show()
        dialog.window?.setLayout(
            (resources.displayMetrics.widthPixels * 0.90f).toInt(),
            (resources.displayMetrics.heightPixels * 0.78f).toInt()
        )
    }

'''
if src.count(diag_method_anchor) != 1:
    raise SystemExit("Sensor diagnostics method anchor mismatch; refusing unsafe patch")
src = src.replace(diag_method_anchor, diag_method + diag_method_anchor, 1)
main.write_text(src, encoding="utf-8")


# ===== SAFE RAW SENSOR ISO PATH =====
# Apply this after the existing UI overlay. RAW/DNG requests are limited to the
# advertised sensor sensitivity range and never request post-RAW boost.
main = root / "java/com/example/deepskymobile/MainActivity.kt"
src = main.read_text(encoding="utf-8")

def patch_camera(old, new, label):
    global src
    count = src.count(old)
    if count == 1:
        src = src.replace(old, new, 1)
        return
    # The UI overlay can alter whitespace or adjacent camera request code.
    # For the ISO request block, locate the complete sensorMax/boost section
    # structurally instead of failing on harmless formatting differences.
    if label == "report actual RAW sensor ISO":
        import re
        # Match the assignment itself; callback formatting varies between source archives.
        pattern = re.compile(r"(?m)^(\s*)lastSensorIso\s*=\s*[^\n]+$")
        matches = list(pattern.finditer(src))
        if len(matches) == 1:
            m = matches[0]
            indent = m.group(1)
            replacement = (
                indent + "val reportedSensorIso = result.get(CaptureResult.SENSOR_SENSITIVITY) ?: 0\n" +
                indent + "val reportedBoost = result.get(CaptureResult.CONTROL_POST_RAW_SENSITIVITY_BOOST) ?: 100\n" +
                indent + "// DNG reports actual sensor sensitivity; post-RAW boost is JPEG-only.\n" +
                indent + "lastSensorIso = if (rawOutputForThisCaptureIsoPatch) reportedSensorIso else " +
                "(reportedSensorIso.toLong() * reportedBoost / 100L).toInt()"
            )
            src = src[:m.start()] + replacement + src[m.end():]
            return
        raise SystemExit(f"{label}: expected exactly one lastSensorIso assignment, found {len(matches)}")
    if label == "limit RAW ISO picker to sensor range":
        import re
        # Match the picker expression structurally: the upstream overlay may
        # reformat or relocate the list without changing its semantics.
        pattern = re.compile(
            r"(?m)^(\s*)val values = listOf\(100, 200, 400, 800, 1600, 3200, 6400, 8000, 10000, 12000\)\s*\n"
            r"\s*\.filter \{ it >= range\.lower && it <= maxEffectiveIso\(info, range\.upper\) \}$"
        )
        matches = list(pattern.finditer(src))
        if len(matches) == 1:
            m = matches[0]
            indent = m.group(1)
            replacement = (
                indent + "val rawOutputSelected = (rawOnlyEnabled && rawOnlySupported) ||\n" +
                indent + "    (rawCaptureEnabled && rawCaptureSupported)\n" +
                indent + "val maximumSelectableIso = if (rawOutputSelected) range.upper else maxEffectiveIso(info, range.upper)\n" +
                indent + "val values = listOf(100, 200, 400, 800, 1600, 3200, 6400, 8000, 10000, 12000)\n" +
                indent + "    .filter { it >= range.lower && it <= maximumSelectableIso }"
            )
            src = src[:m.start()] + replacement + src[m.end():]
            return
        raise SystemExit(f"{label}: expected one ISO picker expression, found {len(matches)}")
    if label == "validate RAW ISO against sensor range":
        import re
        pattern = re.compile(
            r"(?m)^(\s*)if \(isoToApply !in isoRange\.lower\.\.maxEffectiveIso\(info, isoRange\.upper\)\) \{$"
        )
        matches = list(pattern.finditer(src))
        if len(matches) == 1:
            m = matches[0]
            indent = m.group(1)
            replacement = (
                indent + "val rawOutputSelected = (rawOnlyEnabled && rawOnlySupported) ||\n" +
                indent + "    (rawCaptureEnabled && rawCaptureSupported)\n" +
                indent + "val maximumSelectableIso = if (rawOutputSelected) isoRange.upper else maxEffectiveIso(info, isoRange.upper)\n" +
                indent + "if (isoToApply !in isoRange.lower..maximumSelectableIso) {"
            )
            src = src[:m.start()] + replacement + src[m.end():]
            return
        raise SystemExit(f"{label}: expected one ISO validation condition, found {len(matches)}")
    if label == "separate sensor ISO from post-RAW boost":
        import re
        pattern = re.compile(
            r"(?ms)^\s*val boostRange = info\?\.getCameraCharacteristic\(\s*"
            r"CameraCharacteristics\.CONTROL_POST_RAW_SENSITIVITY_BOOST_RANGE\)\s*"
            r"if \(boostRange != null(?:\s*&&[^\n]*)?\) \{\n"
            r".*?^\s{16}\}",
        )
        matches = list(pattern.finditer(src))
        if len(matches) == 1:
            # Keep the existing sensor ISO assignment (already clamped to the
            # advertised sensor range); guard only the processed-output boost.
            m = matches[0]
            guarded = "                if (!rawOutputForThisCaptureIsoPatch) {\n" + m.group(0) + "\n                }"
            src = src[:m.start()] + guarded + src[m.end():]
            return
        raise SystemExit(f"{label}: expected exactly one post-RAW boost block, found {len(matches)}")
    raise SystemExit(f"{label}: expected exactly one source match, found {count}; refusing unsafe camera patch")

patch_camera(
'''        when {
            rawOnlyEnabled && rawOnlySupported -> builder.setOutputFormat(ImageCapture.OUTPUT_FORMAT_RAW)
            rawCaptureEnabled && rawCaptureSupported -> builder.setOutputFormat(ImageCapture.OUTPUT_FORMAT_RAW_JPEG)
        }
        builder.camera2Interop {
''',
'''        val rawOutputForThisCaptureIsoPatch =
            (rawOnlyEnabled && rawOnlySupported) || (rawCaptureEnabled && rawCaptureSupported)
        when {
            rawOnlyEnabled && rawOnlySupported -> builder.setOutputFormat(ImageCapture.OUTPUT_FORMAT_RAW)
            rawCaptureEnabled && rawCaptureSupported -> builder.setOutputFormat(ImageCapture.OUTPUT_FORMAT_RAW_JPEG)
        }
        builder.camera2Interop {
''',
"freeze RAW output mode for capture"
)

patch_camera(
'''                val sensorMax = info?.getCameraCharacteristic(
                    CameraCharacteristics.SENSOR_INFO_SENSITIVITY_RANGE)?.upper ?: iso
                val sensorIso = iso.coerceAtMost(sensorMax)
                stillCaptureRequest[CaptureRequest.SENSOR_SENSITIVITY] = sensorIso
                val boostRange = info?.getCameraCharacteristic(
                    CameraCharacteristics.CONTROL_POST_RAW_SENSITIVITY_BOOST_RANGE)
                if (boostRange != null) {
                    stillCaptureRequest[CaptureRequest.CONTROL_POST_RAW_SENSITIVITY_BOOST] =
                        (iso * 100L / sensorIso).toInt().coerceIn(boostRange.lower, boostRange.upper)
                }
''',
'''                val sensorRange = info?.getCameraCharacteristic(
                    CameraCharacteristics.SENSOR_INFO_SENSITIVITY_RANGE)
                if (sensorRange == null || iso !in sensorRange.lower..sensorRange.upper) {
                    throw IllegalArgumentException("Requested sensor ISO $iso is outside the advertised range $sensorRange")
                }
                val sensorIso = iso.coerceIn(sensorRange.lower, sensorRange.upper)
                stillCaptureRequest[CaptureRequest.SENSOR_SENSITIVITY] = sensorIso

                // POST_RAW_SENSITIVITY_BOOST is a processed-output control. Do not
                // request it for RAW/DNG or RAW+JPEG captures: preserve the native
                // sensor mosaic and keep its ISO independent of JPEG rendering.
                if (!rawOutputForThisCaptureIsoPatch) {
                    val boostRange = info?.getCameraCharacteristic(
                        CameraCharacteristics.CONTROL_POST_RAW_SENSITIVITY_BOOST_RANGE)
                    if (boostRange != null && iso > sensorIso) {
                        stillCaptureRequest[CaptureRequest.CONTROL_POST_RAW_SENSITIVITY_BOOST] =
                            (iso * 100L / sensorIso).toInt().coerceIn(boostRange.lower, boostRange.upper)
                    }
                }
''',
"separate sensor ISO from post-RAW boost"
)

patch_camera(
'''                    val boost = result.get(CaptureResult.CONTROL_POST_RAW_SENSITIVITY_BOOST) ?: 100
                    lastSensorIso = ((result.get(CaptureResult.SENSOR_SENSITIVITY) ?: 0).toLong() * boost / 100L).toInt()
''',
'''                    val reportedSensorIso = result.get(CaptureResult.SENSOR_SENSITIVITY) ?: 0
                    val reportedBoost = result.get(CaptureResult.CONTROL_POST_RAW_SENSITIVITY_BOOST) ?: 100
                    // The displayed DNG ISO is the actual sensor sensitivity only.
                    // JPEG-only post-RAW boost must never be folded into RAW reporting.
                    lastSensorIso = if (rawOutputForThisCaptureIsoPatch) {
                        reportedSensorIso
                    } else {
                        (reportedSensorIso.toLong() * reportedBoost / 100L).toInt()
                    }
''',
"report actual RAW sensor ISO"
)

# Remove the orphaned branch left by the upstream multi-line ISO expression.
# The callback above now replaces the entire lastSensorIso calculation.
src = "\n".join(
    line for line in src.splitlines()
    if "else (sensorIso.toLong() * boost / 100L).toInt()" not in line
) + "\n"

# The supplied camera source has no maxEffectiveIso-based picker expression.
# Keep its existing ISO picker unchanged; validate sensor ISO at capture-request time.

# No speculative UI-side ISO validation patch: the capture request validates against
# SENSOR_INFO_SENSITIVITY_RANGE immediately before applying SENSOR_SENSITIVITY.

main.write_text(src, encoding="utf-8")
print("Applied safe RAW sensor ISO separation; JPEG-only boost remains isolated.")

# CI diagnostic: print the exact generated Kotlin around the compiler failure.
main = root / "java/com/example/deepskymobile/MainActivity.kt"
generated = main.read_text(encoding="utf-8").splitlines()
print("===== GENERATED KOTLIN LINES 1658-1685 =====")
for line_no in range(1658, min(1685, len(generated)) + 1):
    print(f"{line_no:04d}: {generated[line_no - 1]}")


# CI diagnostics for the four stability findings; print focused source context.
tokens = ("updateLatestThumbnail", "stackExecutor", "jpegProcessingExecutor",
          "Uri.fromFile", "FileProvider", "onDestroy", "OutOfMemoryError",
          "catch (error: Exception)")
for token in tokens:
    positions = [i for i, line in enumerate(generated) if token in line]
    print(f"===== SOURCE TOKEN {token}: {positions[:12]} =====")
    for pos in positions[:4]:
        lo, hi = max(0, pos - 8), min(len(generated), pos + 18)
        for n in range(lo, hi):
            print(f"{n + 1:04d}: {generated[n]}")
manifest = root.parent / "AndroidManifest.xml"
if manifest.exists():
    print("===== ANDROID MANIFEST =====")
    print(manifest.read_text(encoding="utf-8"))

# ===== PREVIEW-ONLY BRIGHTNESS LIFT =====
# A translucent white display layer raises the apparent brightness of the short
# CameraX preview frames. It is deliberately placed above PreviewView only;
# ImageCapture, Camera2 still requests, RAW/DNG pixels, ISO and exposure are untouched.
main = root / "java/com/example/deepskymobile/MainActivity.kt"
src = main.read_text(encoding="utf-8")
preview_anchor = """        root.addView(gridOverlay, FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT
        ).apply {
            topMargin = dp(88)
            bottomMargin = dp(245)
            leftMargin = dp(8)
            rightMargin = dp(8)
        })
"""
preview_lift = """        // DISPLAY-ONLY lift: brighten the live framing preview without changing capture.
        val previewBrightnessLift = View(this).apply {
            setBackgroundColor(0x33FFFFFF)
            isClickable = false
            isFocusable = false
            contentDescription = "Live view brightness enhancement"
        }
        root.addView(previewBrightnessLift, FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT
        ).apply {
            topMargin = dp(88)
            bottomMargin = dp(245)
            leftMargin = dp(8)
            rightMargin = dp(8)
        })

""" + preview_anchor
if src.count(preview_anchor) != 1:
    raise SystemExit("Preview brightness anchor mismatch; refusing unsafe patch.")
src = src.replace(preview_anchor, preview_lift, 1)
main.write_text(src, encoding="utf-8")
print("Applied preview-only 20% brightness lift; still capture and RAW/DNG pipeline unchanged.")
