package com.example.deepskymobile

/**
 * Conservative Bayer-mosaic noise reducer foundation.
 *
 * Operates on unsigned 16-bit sensor samples stored in a ShortArray. The caller must supply
 * a writable copy of the original mosaic and calibrated black/white/noise levels. It does
 * not modify DNG metadata or fabricate ISO information.
 *
 * Same-colour CFA samples are compared at two-pixel spacing. Extreme isolated outliers are
 * corrected first; a restrained median blend is then applied only to smooth shadow regions.
 * Bright structures and local edges are protected to reduce the risk of erasing faint stars.
 *
 * IMPORTANT: CameraX currently writes DNG internally. This processor is not yet connected to
 * the saved DNG path. Integration is intentionally deferred until a real Samsung A07 DNG
 * sample confirms its compression, bit depth, CFA pattern, black levels and row layout.
 * Never describe a DNG as denoised until the RAW mosaic has actually been processed and saved.
 */
internal object RawBayerNoiseReducer {
    data class Result(val correctedHotPixels: Int, val smoothedSamples: Int)

    private val sameColourOffsets = intArrayOf(
        -2, -2, -2, 0, -2, 2,
         0, -2,         0, 2,
         2, -2,  2, 0,  2, 2
    )

    /**
     * Processes a writable Bayer mosaic in place.
     *
     * @param samples unsigned 16-bit sensor samples represented by ShortArray
     * @param width mosaic width in pixels
     * @param height mosaic height in pixels
     * @param blackLevel sensor black level in sample units
     * @param whiteLevel sensor saturation level in sample units
     * @param noiseFloor estimated per-sample noise floor above black level
     * @param strength 0 disables processing; 1..3 controls shadow smoothing
     */
    fun processInPlace(
        samples: ShortArray,
        width: Int,
        height: Int,
        blackLevel: Int,
        whiteLevel: Int,
        noiseFloor: Int,
        strength: Int
    ): Result {
        if (strength <= 0 || width < 5 || height < 5 ||
            samples.size.toLong() < width.toLong() * height.toLong()) {
            return Result(0, 0)
        }

        val black = blackLevel.coerceAtLeast(0)
        val white = whiteLevel.coerceAtLeast(black + 1)
        val sigma = noiseFloor.coerceAtLeast(1)
        val hotThreshold = maxOf(sigma * 8, (white - black) / 250)
        val shadowLimitAboveBlack = sigma * 10
        val maxLocalSpread = sigma * (5 + strength * 2)
        val blend = when (strength.coerceIn(1, 3)) {
            1 -> 0.15f
            2 -> 0.25f
            else -> 0.35f
        }

        val source = samples.copyOf()
        val neighbours = IntArray(8)
        var hot = 0
        var smoothed = 0

        for (y in 2 until height - 2) {
            val row = y * width
            for (x in 2 until width - 2) {
                val index = row + x
                val centre = source[index].toInt() and 0xffff
                var min = Int.MAX_VALUE
                var max = Int.MIN_VALUE

                for (n in 0 until 8) {
                    val dy = sameColourOffsets[n * 2]
                    val dx = sameColourOffsets[n * 2 + 1]
                    val value = source[index + dy * width + dx].toInt() and 0xffff
                    neighbours[n] = value
                    if (value < min) min = value
                    if (value > max) max = value
                }

                val median = median8(neighbours)
                val spread = max - min

                // Remove only an extreme isolated outlier. Nearby bright samples protect stars.
                if (centre > median + hotThreshold &&
                    spread <= hotThreshold * 2 &&
                    !hasBrightImmediateNeighbour(source, index, width, centre, median, hotThreshold)) {
                    samples[index] = median.coerceIn(black, white).toShort()
                    hot++
                    continue
                }

                val aboveBlack = centre - black
                if (aboveBlack in 0..shadowLimitAboveBlack &&
                    spread <= maxLocalSpread &&
                    centre <= median + sigma * 3) {
                    val filtered = (centre * (1f - blend) + median * blend).toInt()
                    if (filtered != centre) {
                        samples[index] = filtered.coerceIn(black, white).toShort()
                        smoothed++
                    }
                }
            }
        }
        return Result(hot, smoothed)
    }

    private fun hasBrightImmediateNeighbour(
        source: ShortArray,
        index: Int,
        width: Int,
        centre: Int,
        sameColourMedian: Int,
        threshold: Int
    ): Boolean {
        val offsets = intArrayOf(
            -width - 1, -width, -width + 1, -1, 1,
            width - 1, width, width + 1
        )
        val protectLevel = maxOf(sameColourMedian + threshold / 2, centre / 3)
        for (offset in offsets) {
            if ((source[index + offset].toInt() and 0xffff) > protectLevel) return true
        }
        return false
    }

    private fun median8(values: IntArray): Int {
        val sorted = values.copyOf()
        for (i in 1 until sorted.size) {
            val value = sorted[i]
            var j = i - 1
            while (j >= 0 && sorted[j] > value) {
                sorted[j + 1] = sorted[j]
                j--
            }
            sorted[j + 1] = value
        }
        return (sorted[3] + sorted[4]) / 2
    }
}
