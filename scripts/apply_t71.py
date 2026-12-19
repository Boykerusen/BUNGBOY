from pathlib import Path
import sys
root=Path(sys.argv[1])/"app/src/main/java/com/boykrsn/bungboy"
(root/"HarmonicPhraseAnalyzer.kt").write_text("""package com.boykrsn.bungboy

import kotlin.math.*

/** Conservative chord voting per bar. Confidence is a template score, not probability. */
object HarmonicPhraseAnalyzer {
    data class Summary(val accepted: Int, val total: Int)
    fun apply(pcm: Pcm, t0: Long, barLen: Double, map: SongMap,
              check: () -> Unit, progress: (Int) -> Unit): Summary {
        val rate = 11025
        var accepted = 0
        val chunkBars = 8
        for (first in 0 until map.nBars step chunkBars) {
            check()
            val end = min(map.nBars, first + chunkBars)
            val startFrame = (t0 + first * barLen).toInt().coerceIn(0, pcm.frames)
            val endFrame = (t0 + end * barLen).toInt().coerceIn(startFrame, pcm.frames)
            val mono = FloatArray((endFrame - startFrame) / 4)
            for (i in mono.indices) {
                val f = startFrame + i * 4
                var sum = 0.0
                for (j in 0 until 4) {
                    val k = (f + j) * 2
                    if (k + 1 < pcm.data.size)
                        sum += (pcm.data[k].toDouble() + pcm.data[k + 1].toDouble()) / 65536.0
                }
                mono[i] = (sum / 4.0).toFloat()
            }
            val result = ChordAnalyzer.analyze(mono, rate, 0.45f, 0.025f)
            val chords = ChordProgressionAdapter.convert(result, confidenceThreshold = 0.45f)
            for (bar in first until end) {
                val a = (t0 + bar * barLen - startFrame) / 44100.0
                val b = (t0 + (bar + 1) * barLen - startFrame) / 44100.0
                val votes = DoubleArray(24)
                var covered = 0.0
                for (ch in chords) {
                    val overlap = max(0.0, min(b, ch.endSeconds) - max(a, ch.startSeconds))
                    if (overlap <= 0.0) continue
                    if (ch.quality != ChordAnalyzer.Quality.MAJOR && ch.quality != ChordAnalyzer.Quality.MINOR) continue
                    val pc = ((ch.rootMidi % 12) + 12) % 12
                    val idx = pc + if (ch.quality == ChordAnalyzer.Quality.MINOR) 12 else 0
                    votes[idx] += overlap * ch.confidence
                    covered += overlap
                }
                val best = votes.indices.maxByOrNull { votes[it] } ?: continue
                val second = votes.indices.filter { it != best }.maxOfOrNull { votes[it] } ?: 0.0
                // Require coverage and separation; otherwise keep existing estimate.
                if (covered >= (b-a)*0.55 && votes[best] > 0.0 && votes[best] >= second*1.20) {
                    map.root[bar] = best % 12
                    map.minor[bar] = best >= 12
                    accepted++
                }
            }
            progress(end * 100 / map.nBars)
        }
        return Summary(accepted, map.nBars)
    }
}
""", encoding="utf-8")
p=root/"RemixEngine.kt"
s=p.read_text()
old="        val map = SongAnalysis.analyze(song, t0, barLen) { p -> progress(40 + p * 6 / 100, 3) }\n        chk()"
new=old+"""
        val harmonic = HarmonicPhraseAnalyzer.apply(song, t0, barLen, map, { chk() }) { p ->
            progress(46 + p * 5 / 100, 3)
        }
        chk()
"""
if s.count(old)!=1: raise SystemExit("T7.1 integration anchor mismatch")
s=s.replace(old,new,1)
p.write_text(s)
print("T7.1 harmonic analysis integrated")
