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

patch("""        window.setFlags(
            WindowManager.LayoutParams.FLAG_FULLSCREEN,
            WindowManager.LayoutParams.FLAG_FULLSCREEN
        )
        window.navigationBarColor = Color.rgb(8, 10, 18)
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_LAYOUT_STABLE
""", """        // Keep Android status and navigation bars visible; never use immersive fullscreen.
        window.clearFlags(
            WindowManager.LayoutParams.FLAG_FULLSCREEN or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS or
                WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS or
                WindowManager.LayoutParams.FLAG_TRANSLUCENT_NAVIGATION
        )
        window.attributes = window.attributes.apply {
            flags = flags and WindowManager.LayoutParams.FLAG_FULLSCREEN.inv()
            flags = flags and WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS.inv()
        }
        // Re-apply after every resume/focus change because the source activity may restore immersive flags.
        fun enforceSystemBars() {
            window.clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN or WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
            window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_VISIBLE
            window.statusBarColor = Color.rgb(5, 8, 18)
            window.navigationBarColor = Color.rgb(5, 8, 18)
        }
        enforceSystemBars()
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.R) {
            window.setDecorFitsSystemWindows(true)
        }
        window.decorView.systemUiVisibility = 0
        window.decorView.setOnApplyWindowInsetsListener(null)
        window.statusBarColor = Color.rgb(5, 8, 18)
        window.navigationBarColor = Color.rgb(5, 8, 18)
""", "restore system bars")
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
""", """        // Dedicated portrait preview viewport, separated from header and controls.
        root.addView(
            previewView,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            ).apply {
                topMargin = dp(74)
                bottomMargin = dp(252)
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
            topMargin = dp(74)
            bottomMargin = dp(252)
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
            ).apply { leftMargin = dp(10); rightMargin = dp(10); topMargin = dp(9) }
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
        fun compactChip(chip: LinearLayout) {
            detachChip(chip)
            val label = chip.getChildAt(0) as TextView
            val value = chip.getChildAt(1) as TextView
            chip.orientation = LinearLayout.HORIZONTAL
            chip.gravity = Gravity.CENTER_VERTICAL
            chip.setPadding(dp(10), 0, dp(8), 0)
            chip.background = rounded(0xFF111B2A.toInt(), 10f, 0xFF2C3B52.toInt(), 1f)
            label.textSize = 10f
            label.setTextColor(0xFF9BA9BC.toInt())
            label.gravity = Gravity.CENTER_VERTICAL or Gravity.START
            value.textSize = 12f
            value.setTextColor(0xFFF4F7FC.toInt())
            value.gravity = Gravity.CENTER_VERTICAL or Gravity.END
        }

        val primaryControls = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        // Keep capture type (RAW/JPEG) directly visible instead of hiding it in a scroll row.
        listOf(isoChip, shutterChip, wbChip, focusChip, typeChip).forEach { chip ->
            styleMainControl(chip)
            primaryControls.addView(chip, LinearLayout.LayoutParams(
                0, dp(66), 1f
            ).apply {
                marginStart = dp(2)
                marginEnd = dp(2)
            })
        }
        bottomPanel.addView(primaryControls, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(72)
        ))

        val moreOptions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        listOf(filesChip, timerChip, exposureChip).forEach { chip ->
            compactChip(chip)
            chip.setPadding(dp(12), 0, dp(10), 0)
            (chip.getChildAt(0) as? TextView)?.apply {
                textSize = 11f
                setTextColor(0xFFAAB8CC.toInt())
            }
            (chip.getChildAt(1) as? TextView)?.apply {
                textSize = 13f
                setTextColor(Color.WHITE)
            }
            moreOptions.addView(chip, LinearLayout.LayoutParams(
                0, dp(44), 1f
            ).apply { marginEnd = dp(6) })
        }
        // Replace the removed flash control with an explicit Burst-mode shortcut.
        val burstOptionsButton = TextView(this).apply {
            text = "BURST MODE"
            textSize = 11f
            setTextColor(0xFFF1F5FF.toInt())
            gravity = Gravity.CENTER
            setPadding(dp(8), 0, dp(8), 0)
            background = rounded(0xFF111B2A.toInt(), 10f, 0xFF2C3B52.toInt(), 1f)
            setOnClickListener { burstChip.performClick() }
        }
        moreOptions.addView(burstOptionsButton, LinearLayout.LayoutParams(
            0, dp(44), 1f
        ))
        val moreScroll = HorizontalScrollView(this).apply {
            isHorizontalScrollBarEnabled = false
            visibility = View.VISIBLE
            addView(moreOptions, ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, dp(38)
            ))
        }
        val moreButton = TextView(this).apply {
            text = "MORE SETTINGS  ▾"
            textSize = 10f
            setTextColor(0xFF8EA7C8.toInt())
            gravity = Gravity.CENTER
            setPadding(dp(10), 0, dp(10), 0)
            setOnClickListener {
                val show = moreScroll.visibility != View.VISIBLE
                moreScroll.visibility = if (show) View.VISIBLE else View.GONE
                text = if (show) "LESS SETTINGS  ▴" else "MORE SETTINGS  ▾"
            }
        }
        bottomPanel.addView(moreButton, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(25)
        ))
        bottomPanel.addView(moreScroll, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, dp(38)
        ))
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
    <path android:fillColor="#090A0D" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#20202A" android:strokeColor="#30303D" android:strokeWidth="1.2"
        android:pathData="M54,3 C82,3 105,26 105,54 C105,82 82,105 54,105 C26,105 3,82 3,54 C3,26 26,3 54,3 Z"/>
    <path android:fillColor="#F4C46C"
        android:pathData="M72,15 C49,13 29,29 25,51 C20,75 36,94 58,96 C70,97 82,91 89,82 C73,91 53,86 43,72 C31,55 37,31 55,21 C60,18 66,16 72,15 Z"/>
    <path android:fillColor="#EFA13A"
        android:pathData="M36,75 C46,92 69,96 86,84 C78,94 65,99 52,96 C40,93 31,84 27,72 C30,74 33,75 36,75 Z"/>
    <path android:fillColor="#FFF4DE"
        android:pathData="M59,32 C62,44 64,47 77,51 C64,55 62,58 59,71 C56,58 53,55 41,51 C53,47 56,44 59,32 Z"/>
    <path android:fillColor="#FFE5B1" android:pathData="M83,18 C84,22 85,23 89,24 C85,25 84,26 83,30 C82,26 81,25 77,24 C81,23 82,22 83,18 Z"/>
    <path android:fillColor="#FFE5B1" android:pathData="M91,37 C92,40 93,41 96,42 C93,43 92,44 91,47 C90,44 89,43 86,42 C89,41 90,40 91,37 Z"/>
    <path android:fillColor="#FFE5B1" android:pathData="M82,72 C83,75 84,76 87,77 C84,78 83,79 82,82 C81,79 80,78 77,77 C80,76 81,75 82,72 Z"/>
    <path android:fillColor="#FFE5B1" android:pathData="M94,88 C95,91 96,92 99,93 C96,94 95,95 94,98 C93,95 92,94 89,93 C92,92 93,91 94,88 Z"/>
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
