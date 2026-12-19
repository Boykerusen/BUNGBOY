from pathlib import Path
import sys
p=Path(sys.argv[1])/"app/src/main/java/com/boykrsn/bungboy/ArrangementPlanner.kt"
s=p.read_text()
def rep(a,b):
 global s
 if s.count(a)!=1: raise SystemExit("T7 patch mismatch: "+a[:100])
 s=s.replace(a,b,1)
rep('''        val high = BooleanArray(nPh) { it >= 1 && phDb[it] >= median + 0.6 }
        if (high.none { it } && nPh >= 2) for (k in 1 until nPh) high[k] = (k % 2 == 1)''','''        // Conservative energy candidates, not a verified chorus classifier.
        // Never invent alternating drops when evidence is weak.
        val high = BooleanArray(nPh) {
            it > 0 && it < nPh - 1 && phDb[it] >= median + 1.5 &&
                phDb[it] - phDb[it - 1] >= 0.7
        }''')
rep('''                    high[k] -> DROP
                    k == nPh - 1 && nPh >= 3 -> OUTRO''','''                    k == nPh - 1 && nPh >= 3 -> OUTRO
                    high[k] -> DROP''')
rep('''        val breakBar = BooleanArray(B) { it + 1 < B && isDropStart[it + 1] }
        val stopBar = BooleanArray(B) { sec[it] == DROP && bip[it] == phraseLen - 1 && it + 1 < B }''','''        val breakBar = BooleanArray(B) { it + 1 < B && isDropStart[it + 1] }
        val stopBar = BooleanArray(B) { sec[it] == DROP && bip[it] == phraseLen - 1 && it + 1 < B }''')
rep('''            add(at, kickSynth, 0.92f * g, Bus.KICK, "Kick sintetis")
            if (kit.kickSample != null && kickVol > 0f) add(at, kit.kickSample, 0.40f * g * kickVol, Bus.KICK, "Kick sampel")''','''            // One kick voice per hit; avoid uncontrolled sample/synth stacking.
            val selected = if (kit.kickSample != null && kickVol > 0f) kit.kickSample else kickSynth
            add(at, selected, 0.80f * g * (if (selected === kickSynth) 1f else kickVol), Bus.KICK, "Kick")''')
rep('''            if (thin) {
                kick(b, 0.0, g)
                kick(b, 2.0, g * 0.85f)
            } else {
                for (x in p.kickBeats) kick(b, x, g)
                for (x in p.ghostBeats) kick(b, x, g * p.ghostGain)
            }''','''            if (thin) {
                if (b % 2 == 0) kick(b, 0.0, g)
            } else {
                for (x in p.kickBeats) kick(b, x, g)
                // Ghost kicks only at phrase endings, not throughout the drop.
                if (bip[b] == phraseLen - 2)
                    for (x in p.ghostBeats) kick(b, x, g * p.ghostGain)
            }''')
rep('''                    if (b >= 1) sub(b, 0.0, 3.9, 0.35f)
                    if (b >= off + phraseLen / 2 || (off == 0 && b >= phraseLen / 2)) {
                        kick(b, 0.0, 0.55f)
                        kick(b, 2.0, 0.45f)
                    }''','''                    // Let the source introduce the song; no added kick or sub.
''')
rep('''                    if (bip[b] == 0) crash(b, 0.5f * fadeO)
                    grooveKicks(b, true, 0.78f * fadeO)
                    snareHit(b, 1.0, 0.55f * fadeO, true)
                    snareHit(b, 3.0, 0.55f * fadeO, true)
                    for (j in 0 until 4) hat(b, j + 0.5, 0.72f * fadeO)
                    sub(b, 0.0, 3.8, 0.5f * fadeO)''','''                    // Leave space for the source vocal; outro fades without new kicks.
                    if (s == VERSE && bip[b] >= phraseLen / 2) {
                        snareHit(b, 1.0, 0.25f, true)
                        snareHit(b, 3.0, 0.25f, true)
                        for (j in 0 until 4) hat(b, j + 0.5, 0.30f)
                    }''')
rep('''                    val dense = (p.hatSub == 4) || (k >= phraseLen / 2 && I > 0.3f)''','''                    val dense = k >= phraseLen / 2 && I > 0.6f''')
rep('''                    val leadOn = (k >= phraseLen / 2) || I > 0.7f''','''                    val leadOn = map.rootConfidence >= 0.12 && k >= phraseLen / 2''')
rep('''        for (s in dropStarts) {
            val bars = min(p.riserBars, s)''','''        for (s in dropStarts) {
            val bars = min(p.riserBars, s)''')
print("T7 conservative arrangement patch applied")
