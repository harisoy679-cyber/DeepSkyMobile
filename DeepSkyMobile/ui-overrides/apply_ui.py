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
        window.clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN)
        window.statusBarColor = Color.rgb(5, 8, 18)
        window.navigationBarColor = Color.rgb(5, 8, 18)
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_VISIBLE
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
    <path android:fillColor="#081226" android:pathData="M54,4A50,50 0,1 0,54 104A50,50 0,1 0,54 4" />
    <path android:fillColor="#4ECBEF" android:pathData="M50,17 L69,25 L63,43 L48,48 L37,34 Z" />
    <path android:fillColor="#7C83F5" android:pathData="M72,29 L89,45 L78,61 L61,56 L61,42 Z" />
    <path android:fillColor="#4ECBEF" android:pathData="M88,65 L78,85 L58,82 L55,65 L68,54 Z" />
    <path android:fillColor="#8A78F6" android:pathData="M54,90 L34,83 L40,65 L55,60 L67,74 Z" />
    <path android:fillColor="#4ECBEF" android:pathData="M20,63 L29,43 L49,46 L52,64 L39,75 Z" />
    <path android:fillColor="#7C83F5" android:pathData="M36,24 L53,17 L64,31 L56,47 L40,44 Z" />
    <path android:fillColor="#F4F7FF" android:pathData="M54,37 L58,49 L71,50 L61,58 L64,71 L54,63 L44,71 L47,58 L37,50 L50,49 Z" />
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
print("DeepSkyMobile UI refresh applied; camera capture logic and stacking/video code are untouched.")
