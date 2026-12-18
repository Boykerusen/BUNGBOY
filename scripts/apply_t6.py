from pathlib import Path
import sys

root = Path(sys.argv[1])
kt = root / "app/src/main/java/com/boykrsn/bungboy"

def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"T6 patch gagal ({label}): ditemukan {count}, harus 1")
    return text.replace(old, new, 1)

p = kt / "RemixEngine.kt"
s = p.read_text()
s = replace_once(s, "    class Result(val file: File, val report: String, val displayName: String)\n",
    "    class Result(val file: File, val report: String, val displayName: String, val savedUri: Uri?)\n\n    private data class SavedFile(val location: String, val uri: Uri?)\n", "Result and SavedFile")
start = s.index("    private fun saveToMusic(")
end = s.index("\n    private fun f1", start)
s = s[:start] + '''    private fun saveToMusic(context: Context, src: File, displayName: String): SavedFile {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val values = ContentValues().apply {
                put(MediaStore.Audio.Media.DISPLAY_NAME, displayName)
                put(MediaStore.Audio.Media.MIME_TYPE, "audio/wav")
                put(MediaStore.Audio.Media.RELATIVE_PATH, "Music/BUNGBOY")
                put(MediaStore.Audio.Media.IS_PENDING, 1)
            }
            val resolver = context.contentResolver
            val uri = resolver.insert(MediaStore.Audio.Media.EXTERNAL_CONTENT_URI, values)
                ?: throw IOException("Gagal membuat file di folder Musik.")
            try {
                val os = resolver.openOutputStream(uri, "w")
                    ?: throw IOException("Gagal membuka file tujuan.")
                os.use { out -> src.inputStream().use { it.copyTo(out) } }
                val published = ContentValues().apply {
                    put(MediaStore.Audio.Media.IS_PENDING, 0)
                }
                val updated = resolver.update(uri, published, null, null)
                if (updated <= 0) throw IOException("Gagal menerbitkan file hasil ke folder Musik.")
                return SavedFile("Musik/BUNGBOY/$displayName", uri)
            } catch (e: Exception) {
                try { resolver.delete(uri, null, null) } catch (_: Exception) {}
                throw e
            }
        }
        val dir = context.getExternalFilesDir(Environment.DIRECTORY_MUSIC) ?: context.filesDir
        dir.mkdirs()
        val dst = File(dir, displayName)
        src.copyTo(dst, overwrite = true)
        return SavedFile(dst.absolutePath, null)
    }
''' + s[end:]
s = replace_once(s, "    private fun f1(v: Double): String = String.format(Locale.US, \"%.1f\", v)\n",
    "    private fun boostDbForAnalysis(lowRatio: Double): Double = (4.0 - lowRatio * 16.0).coerceIn(0.0, 4.0)\n\n    private fun f1(v: Double): String = String.format(Locale.US, \"%.1f\", v)\n", "adaptive boost helper")
s = replace_once(s, "val a = abs(p.data[i].toInt()).toFloat()", "val a = abs(p.data[i].toInt().toFloat())", "PCM peak handling")
s = replace_once(s, "while (first < n && abs(p.data[first * 2].toInt()) < thr && abs(p.data[first * 2 + 1].toInt()) < thr) first++",
    "while (first < n && abs(p.data[first * 2].toInt().toFloat()) < thr && abs(p.data[first * 2 + 1].toInt().toFloat()) < thr) first++", "PCM trim handling")
s = replace_once(s, "        val songGainDb = (-16.0 - map.rmsDb).coerceIn(-12.0, 6.0)\n",
    "        val songGainDb = (-16.0 - map.rmsDb).coerceIn(-12.0, 6.0)\n        val boostDb = boostDbForAnalysis(map.lowRatio)\n", "calculate adaptive boost")
s = replace_once(s, "{ lin, pre -> mk(lin, pre) }, baseGains, preset, plan.excerptStart, plan.excerptEnd, cancel",
    "{ lin, pre -> mk(lin, pre) }, baseGains, preset, boostDb, plan.excerptStart, plan.excerptEnd, cancel", "pass boost to automix")
s = replace_once(s, "        val boostDb = (4.0 - map.lowRatio * 16.0).coerceIn(0.0, 4.0)\n        val chain = MasterChain(44100, boostDb, -1.0)",
    "        val chain = MasterChain(44100, boostDb, -1.0)", "reuse boost in final chain")
s = replace_once(s, '''        val savedAt = try {
            saveToMusic(context, tmp, displayName)
        } catch (e: Exception) {
            "GAGAL disimpan ke Musik (" + (e.message ?: "kesalahan tidak dikenal") + "). File sementara: " + tmp.absolutePath
        }
''', '''        val saved = try {
            saveToMusic(context, tmp, displayName)
        } catch (e: Exception) {
            SavedFile("GAGAL disimpan ke Musik (" + (e.message ?: "kesalahan tidak dikenal") + "). File sementara: " + tmp.absolutePath, null)
        }
        val savedAt = saved.location
''', "saved URI")
s = replace_once(s, "return Result(tmp, sb.toString(), displayName)", "return Result(tmp, sb.toString(), displayName, saved.uri)", "Result URI")
p.write_text(s)

p = kt / "AutoMixer.kt"
s = p.read_text()
s = replace_once(s, "        preset: RemixPreset,\n        start: Long,", "        preset: RemixPreset,\n        bassBoostDb: Double,\n        start: Long,", "AutoMixer boost parameter")
s = replace_once(s, "val chain = MasterChain(44100, 2.0, -1.0)", "val chain = MasterChain(44100, bassBoostDb, -1.0)", "AutoMixer boost chain")
p.write_text(s)

p = kt / "RemixPanel.kt"
s = p.read_text()
s = replace_once(s, "import android.app.Activity\n", "import android.app.Activity\nimport android.content.Intent\n", "Intent import")
s = replace_once(s, "    private var resultFile: File? = null\n", "    private var resultFile: File? = null\n    private var lastSavedUri: Uri? = null\n", "saved URI state")
s = replace_once(s, "    private lateinit var playButton: Button\n", "    private lateinit var playButton: Button\n    private lateinit var shareButton: Button\n", "share button field")
s = replace_once(s, "        card.addView(playButton, lp(top = 6))\n", '''        card.addView(playButton, lp(top = 6, bottom = 4))
        shareButton = styledButton("↗  BAGIKAN / SIMPAN SALINAN", PINK).apply {
            visibility = View.GONE
            setOnClickListener { shareResult() }
        }
        card.addView(shareButton, lp(bottom = 2))
''', "share button UI")
s = replace_once(s, '        result.text = ""\n', '        result.text = ""\n        shareButton.visibility = View.GONE\n', "hide stale share button")
s = replace_once(s, "                    resultFile = res.file\n",
    "                    resultFile = res.file\n                    lastSavedUri = res.savedUri\n                    shareButton.visibility = if (res.savedUri != null) View.VISIBLE else View.GONE\n", "show share button")
s = replace_once(s, "    private fun stopPlayer() {\n", '''    private fun shareResult() {
        val uri = lastSavedUri
        if (uri == null) {
            status.text = "File tersimpan di Musik/BUNGBOY, tetapi berbagi langsung tidak tersedia pada versi Android ini."
            return
        }
        val send = Intent(Intent.ACTION_SEND).apply {
            type = "audio/wav"
            putExtra(Intent.EXTRA_STREAM, uri)
            putExtra(Intent.EXTRA_SUBJECT, "BUNGBOY DJ Remix")
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            clipData = android.content.ClipData.newUri(activity.contentResolver, "BUNGBOY remix", uri)
        }
        activity.startActivity(Intent.createChooser(send, "Bagikan hasil remix"))
    }

    private fun stopPlayer() {
''', "share action")
p.write_text(s)

print("T6 patch applied successfully")
