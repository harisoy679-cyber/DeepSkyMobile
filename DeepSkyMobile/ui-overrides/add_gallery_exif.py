from pathlib import Path

main = Path("DeepSkyMobile/app/src/main/java/com/example/deepskymobile/MainActivity.kt")
gradle = Path("DeepSkyMobile/app/build.gradle")
src = main.read_text(encoding="utf-8")
g = gradle.read_text(encoding="utf-8")

dep = "    implementation 'androidx.exifinterface:exifinterface:1.4.2'\n"
if "androidx.exifinterface:exifinterface" not in g:
    marker = "dependencies {\n"
    if g.count(marker) != 1:
        raise SystemExit("Could not safely locate dependencies block")
    g = g.replace(marker, marker + dep, 1)
    gradle.write_text(g, encoding="utf-8")

if "androidx.exifinterface.media.ExifInterface" not in src:
    marker = "import androidx.camera.view.PreviewView\n"
    if src.count(marker) != 1:
        raise SystemExit("Could not safely locate import insertion point")
    src = src.replace(marker, marker + "import androidx.exifinterface.media.ExifInterface\n", 1)

method = """
    /** Write capture facts into the JPEG so Gallery can show real shooting details. */
    private fun writePhotoExif(uri: Uri) {
        try {
            contentResolver.openFileDescriptor(uri, "rw")?.use { descriptor ->
                val exif = ExifInterface(descriptor.fileDescriptor)
                exif.setAttribute(ExifInterface.TAG_MAKE, Build.MANUFACTURER ?: "Samsung")
                exif.setAttribute(ExifInterface.TAG_MODEL, Build.MODEL ?: "Android")
                exif.setAttribute(ExifInterface.TAG_SOFTWARE, "DeepSkyMobile Pro")
                exif.setAttribute(
                    ExifInterface.TAG_DATETIME_ORIGINAL,
                    SimpleDateFormat("yyyy:MM:dd HH:mm:ss", Locale.US).format(Date())
                )

                val exposure = lastSensorExposureNs
                if (exposure > 0L) {
                    exif.setAttribute(ExifInterface.TAG_EXPOSURE_TIME, "$exposure/1000000000")
                    exif.setAttribute(ExifInterface.TAG_SHUTTER_SPEED_VALUE,
                        String.format(Locale.US, "%.4f", kotlin.math.ln(1.0 / (exposure / 1_000_000_000.0)) / kotlin.math.ln(2.0)))
                }
                if (lastSensorIso > 0) {
                    exif.setAttribute(ExifInterface.TAG_ISO_SPEED_RATINGS, lastSensorIso.toString())
                }

                val info = try { camera?.let { Camera2CameraInfo.from(it.cameraInfo) } } catch (_: Exception) { null }
                val aperture = try {
                    info?.getCameraCharacteristic(CameraCharacteristics.LENS_INFO_AVAILABLE_APERTURES)
                        ?.firstOrNull()
                } catch (_: Exception) { null }
                if (aperture != null && aperture > 0f) {
                    exif.setAttribute(ExifInterface.TAG_F_NUMBER, String.format(Locale.US, "%.1f/1", aperture))
                    exif.setAttribute(ExifInterface.TAG_APERTURE_VALUE,
                        String.format(Locale.US, "%.3f", 2.0 * (kotlin.math.ln(aperture) / kotlin.math.ln(2.0))))
                }

                val focal = try {
                    info?.getCameraCharacteristic(CameraCharacteristics.LENS_INFO_AVAILABLE_FOCAL_LENGTHS)
                        ?.firstOrNull()
                } catch (_: Exception) { null }
                val physical = try {
                    info?.getCameraCharacteristic(CameraCharacteristics.SENSOR_INFO_PHYSICAL_SIZE)
                } catch (_: Exception) { null }
                if (focal != null && focal > 0f) {
                    exif.setAttribute(ExifInterface.TAG_FOCAL_LENGTH,
                        String.format(Locale.US, "%.2f/100", focal * 100f))
                    if (physical != null && physical.width > 0f && physical.height > 0f) {
                        val sensorDiagonal = kotlin.math.sqrt(
                            physical.width * physical.width + physical.height * physical.height
                        )
                        val equivalent = (focal * 43.2666f / sensorDiagonal).toInt().coerceAtLeast(1)
                        exif.setAttribute(ExifInterface.TAG_FOCAL_LENGTH_IN_35MM_FILM, equivalent.toString())
                    }
                }

                val awb = selectedAwbMode
                exif.setAttribute(
                    ExifInterface.TAG_WHITE_BALANCE,
                    if (awb == CaptureRequest.CONTROL_AWB_MODE_AUTO) "0" else "1"
                )

                val ev = try {
                    val state = camera?.cameraInfo?.exposureState
                    (state?.exposureCompensationIndex ?: 0) *
                        (state?.exposureCompensationStep?.toFloat() ?: 1f)
                } catch (_: Exception) { 0f }
                exif.setAttribute(ExifInterface.TAG_EXPOSURE_BIAS_VALUE,
                    String.format(Locale.US, "%.2f/1", ev))
                exif.saveAttributes()
            }
        } catch (error: Exception) {
            android.util.Log.w("DeepSkyMobile", "Could not write JPEG EXIF metadata", error)
        }
    }

"""
anchor = "    /** Apply conservative single-frame cleanup to the rendered JPEG only; DNG remains untouched. */\n"
if "private fun writePhotoExif(uri: Uri)" not in src:
    if src.count(anchor) != 1:
        raise SystemExit("Could not safely locate JPEG save helper")
    src = src.replace(anchor, method + anchor, 1)

needle = """            val cleanedLabel = when {
                denoise && hotLevel > 0 -> "CLEANED + HOT PIXEL FIX"
"""
replace = """            // Write EXIF after JPEG processing because a pixel rewrite can discard metadata.
            writePhotoExif(uri)
            val cleanedLabel = when {
                denoise && hotLevel > 0 -> "CLEANED + HOT PIXEL FIX"
"""
if "Write EXIF after JPEG processing" not in src:
    if src.count(needle) != 1:
        raise SystemExit("Could not safely locate JPEG post-processing point")
    src = src.replace(needle, replace, 1)

main.write_text(src, encoding="utf-8")
print("Added EXIF metadata writing for JPEG captures.")
