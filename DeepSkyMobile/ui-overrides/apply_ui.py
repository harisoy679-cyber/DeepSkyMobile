# UI overlay is applied after extracting the preserved source archive.
from pathlib import Path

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
            contentDescription = "DeepSky aperture logo"
        }
""", "header logo")
patch("""        titleColumn.addView(text("DEEPSKY", 21f, Color.WHITE, true))
        titleColumn.addView(text("COSMIC CAMERA", 10f, 0xFF54DDF5.toInt(), true))
""", """        titleColumn.addView(text("DEEPSKY MOBILE", 18f, Color.WHITE, true))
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
""", "portrait orientation")

styles = root / "res/values/styles.xml"
s = styles.read_text(encoding="utf-8").replace("#05060D", "#050812").replace("#7DD6C9", "#70DDF4").replace("#080A12", "#050812")
styles.write_text(s, encoding="utf-8")

# Rebuild the portrait camera controls as two compact, balanced columns.
# Existing chip objects and their click listeners are retained; camera/RAW logic is untouched.
main = root / "java/com/example/deepskymobile/MainActivity.kt"
src = main.read_text(encoding="utf-8")

old_scroller = """        val controlsScroller = HorizontalScrollView(this).apply {
            isHorizontalScrollBarEnabled = false
            clipToPadding = false
        }
"""
new_scroller = """        val controlsScroller = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            clipToPadding = false
        }
"""
if src.count(old_scroller) != 1:
    raise SystemExit("controlsScroller anchor mismatch; refusing to alter camera source")
src = src.replace(old_scroller, new_scroller, 1)

old_rows = """        controlsScroller.addView(controlsRow)
        bottomPanel.addView(
            controlsScroller,
            LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                dp(98)
            )
        )
"""
new_rows = """        // The two columns group capture utilities separately from manual exposure.
        val allCameraChips = listOf(
            filesChip, typeChip, exposureChip, isoChip, shutterChip,
            focusChip, flashChip, timerChip, burstChip, wbChip
        )
        fun compactChip(chip: LinearLayout) {
            (chip.parent as? ViewGroup)?.removeView(chip)
            val label = chip.getChildAt(0) as TextView
            val value = chip.getChildAt(1) as TextView
            chip.removeAllViews()
            chip.orientation = LinearLayout.HORIZONTAL
            chip.gravity = Gravity.CENTER_VERTICAL
            chip.setPadding(dp(11), 0, dp(9), 0)
            chip.background = rounded(0xFF17243A.toInt(), 10f, 0xFF3A4B68.toInt(), 1f)
            chip.elevation = dp(1).toFloat()
            label.textSize = 9.5f
            label.setTextColor(0xFF9EADC5.toInt())
            label.gravity = Gravity.CENTER_VERTICAL or Gravity.START
            value.textSize = 12f
            value.setTextColor(0xFFECF5FF.toInt())
            value.gravity = Gravity.CENTER_VERTICAL or Gravity.END
            chip.addView(label, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.MATCH_PARENT, 0.48f))
            chip.addView(value, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.MATCH_PARENT, 0.52f))
        }
        fun buildControlColumn(title: String, indices: List<Int>): LinearLayout {
            val column = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.TOP
            }
            column.addView(text(title, 9f, 0xFF91A6C5.toInt(), true),
                LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(17)).apply {
                    bottomMargin = dp(4)
                })
            indices.forEach { index ->
                val chip = allCameraChips[index]
                compactChip(chip)
                column.addView(chip, LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, dp(30)
                ).apply { bottomMargin = dp(3) })
            }
            return column
        }
        val captureColumn = buildControlColumn("CAPTURE", listOf(0, 1, 7, 2))
        val manualColumn = buildControlColumn("MANUAL CONTROLS", listOf(3, 4, 9, 5, 6))
        val controlGrid = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.TOP
        }
        controlGrid.addView(captureColumn, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f).apply {
            marginEnd = dp(7)
        })
        val columnDivider = View(this).apply { setBackgroundColor(0xFF34445E.toInt()) }
        controlGrid.addView(columnDivider, LinearLayout.LayoutParams(dp(1), dp(188)))
        controlGrid.addView(manualColumn, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f).apply {
            marginStart = dp(7)
        })
        controlsScroller.removeAllViews()
        controlsScroller.addView(controlGrid, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        ))
        bottomPanel.addView(controlsScroller, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        ))
"""
if src.count(old_rows) != 1:
    raise SystemExit("controls row anchor mismatch; refusing to alter camera source")
src = src.replace(old_rows, new_rows, 1)

# Compact capture dock; preserve the original capturePhoto() listener.
capture_anchor = """        val captureRow = FrameLayout(this).apply {
            layoutParams = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                dp(112)
            )
        }
"""
capture_replacement = """        val captureRow = FrameLayout(this).apply {
            layoutParams = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                dp(72)
            )
        }
"""
if src.count(capture_anchor) != 1:
    raise SystemExit("capture row anchor mismatch; refusing unsafe layout change")
src = src.replace(capture_anchor, capture_replacement, 1)
if src.count("FrameLayout.LayoutParams(dp(88), dp(88), Gravity.CENTER)") != 1:
    raise SystemExit("shutter dimensions anchor mismatch")
src = src.replace("FrameLayout.LayoutParams(dp(88), dp(88), Gravity.CENTER)",
                  "FrameLayout.LayoutParams(dp(60), dp(60), Gravity.CENTER)", 1)
if src.count("FrameLayout.LayoutParams(dp(76), dp(62), Gravity.END or Gravity.CENTER_VERTICAL)") != 1:
    raise SystemExit("thumbnail dimensions anchor mismatch")
src = src.replace("FrameLayout.LayoutParams(dp(76), dp(62), Gravity.END or Gravity.CENTER_VERTICAL)",
                  "FrameLayout.LayoutParams(dp(54), dp(54), Gravity.END or Gravity.CENTER_VERTICAL)", 1)
if src.count("FrameLayout.LayoutParams(dp(90), dp(48), Gravity.START or Gravity.CENTER_VERTICAL)") != 1:
    raise SystemExit("photo counter dimensions anchor mismatch")
src = src.replace("FrameLayout.LayoutParams(dp(90), dp(48), Gravity.START or Gravity.CENTER_VERTICAL)",
                  "FrameLayout.LayoutParams(dp(72), dp(42), Gravity.START or Gravity.CENTER_VERTICAL)", 1)

# Move Grid into a compact bottom mode strip beside Burst and the active Photo mode.
mode_anchor = """        bottomPanel.addView(captureRow)
        root.addView(
            bottomPanel,
"""
mode_replacement = """        bottomPanel.addView(captureRow)

        previewTools.removeView(gridButton)
        val modeStrip = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
            setPadding(dp(2), dp(4), dp(2), 0)
        }
        compactChip(burstChip)
        modeStrip.addView(burstChip, LinearLayout.LayoutParams(0, dp(32), 1f).apply {
            marginEnd = dp(6)
        })
        gridButton.text = "GRID OFF"
        gridButton.textSize = 10f
        gridButton.background = rounded(0xFF111E33.toInt(), 10f, 0xFF2B405F.toInt(), 1f)
        modeStrip.addView(gridButton, LinearLayout.LayoutParams(0, dp(32), 1f).apply {
            marginEnd = dp(6)
        })
        val photoMode = text("PHOTO", 10f, 0xFF071522.toInt(), true).apply {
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
    raise SystemExit("bottom mode-strip anchor mismatch; refusing to alter camera source")
src = src.replace(mode_anchor, mode_replacement, 1)

# Align preview and guide to the actual height of the redesigned bottom dock.
src = src.replace("bottomMargin = dp(226)", "bottomMargin = dp(301)")
main.write_text(src, encoding="utf-8")

# Keep the two system bars visible and the activity portrait-first.
orientation_line = "        super.onCreate(savedInstanceState)\n"
if src.count(orientation_line) != 1:
    raise SystemExit("onCreate orientation anchor mismatch")
# Portrait is already enforced by the earlier overlay stage.

# Minimal lens/aperture mark: clean concentric rings, six straight aperture blades, no glow.
drawable = root / "res/drawable/ic_aperture_star.xml"
drawable.write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#0B1428" android:pathData="M12,0 L96,0 Q108,0 108,12 L108,96 Q108,108 96,108 L12,108 Q0,108 0,96 L0,12 Q0,0 12,0 Z"/>
    <path android:fillColor="@android:color/transparent" android:strokeColor="#55CBE8" android:strokeWidth="3" android:pathData="M54,12 A42,42 0,1 1,53.9 12"/>
    <path android:fillColor="@android:color/transparent" android:strokeColor="#A9DCEC" android:strokeWidth="2" android:pathData="M54,25 A29,29 0,1 1,53.9 25"/>
    <path android:fillColor="@android:color/transparent" android:strokeColor="#55CBE8" android:strokeWidth="3" android:pathData="M54,25 L54,42 M79,39 L65,48 M79,69 L65,60 M54,83 L54,66 M29,69 L43,60 M29,39 L43,48"/>
    <path android:fillColor="#0B1428" android:strokeColor="#EAF8FF" android:strokeWidth="2" android:pathData="M54,39 L67,46 L67,62 L54,69 L41,62 L41,46 Z"/>
    <path android:fillColor="#55CBE8" android:pathData="M54,43 L58,50 L65,54 L58,58 L54,65 L50,58 L43,54 L50,50 Z"/>
</vector>
""", encoding="utf-8")

print("Portrait camera UI rebuilt: balanced control columns, compact shutter dock, Burst/Grid/Photo strip, minimal aperture icon.")
