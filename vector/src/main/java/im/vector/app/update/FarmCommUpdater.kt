package im.vector.app.update

import android.app.Activity
import android.app.AlertDialog
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import androidx.core.content.FileProvider
import org.json.JSONObject
import timber.log.Timber
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.Executors

/**
 * Lightweight GitHub-Releases in-app updater. No new dependencies:
 * stdlib HttpURLConnection + org.json + DownloadManager + FileProvider.
 *
 * - Non-blocking; fails silently on any network/parse error (never crashes/blocks startup).
 * - Checks the GitHub "latest" release, throttled to once per 6h via SharedPreferences,
 *   on a background thread.
 * - Compares the release tag to the running version name; offers .apk asset download + install.
 * - Same-signing-key install => zero data loss. Ephemeral CI builds cannot update
 *   production installs (Android will refuse).
 */
object FarmCommUpdater {

    private const val TAG = "FarmCommUpdater"
    private const val RELEASE_URL =
        "https://api.github.com/repos/brahmanand82727-debug/farmcomm/releases/latest"
    private const val PREFS = "farmcomm_updater_prefs"
    private const val KEY_LAST_CHECK = "last_check_ms"
    private const val KEY_LAST_CODE = "last_seen_code"
    private const val THROTTLE_MS = 6L * 60 * 60 * 1000 // 6 hours

    /**
     * Latest release versionCode, parsed from the release body as `versionCode: <N>`.
     * Returns null when the body has no such line or N is not numeric, so we never
     * compare a tag string to a numeric version code (the old false-positive bug).
     */
    private fun releaseVersionCode(releaseBody: String): Long? {
            return try {
                val m = Regex("""versionCode:\s*(\d+)""").find(releaseBody) ?: return null
                m.groupValues[1].toLongOrNull()
            } catch (t: Throwable) {
                Timber.d(t, "FarmCommUpdater versionCode parse failed")
                null
            }
        }

    private fun currentVersionCode(context: Context): Long? = try {
        context.packageManager.getPackageInfo(context.packageName, 0).longVersionCode
    } catch (t: Throwable) {
        Timber.d(t, "FarmCommUpdater versionCode read failed")
        null
    }

    private val executor = Executors.newSingleThreadExecutor()
    private val main = Handler(Looper.getMainLooper())

    /** Call from an Activity onResume (gated internally by the 6h throttle). */
    fun maybeCheck(activity: Activity) {
        val context = activity.applicationContext
        executor.execute {
            try {
                val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
                val now = System.currentTimeMillis()
                if (now - prefs.getLong(KEY_LAST_CHECK, 0L) < THROTTLE_MS) return@execute

                val releaseBody = httpGetJson(RELEASE_URL) ?: return@execute
                prefs.edit().putLong(KEY_LAST_CHECK, now).apply()

                val latestCode = releaseVersionCode(releaseBody) ?: return@execute
                val currentCode = currentVersionCode(context) ?: return@execute
                // Only offer an update when the release's versionCode is strictly greater.
                // Tags (e.g. v0.1.0-ci) are never compared to versionName (e.g. 1.6.68-dev).
                if (latestCode <= currentCode) return@execute
                if (latestCode == prefs.getLong(KEY_LAST_CODE, 0L)) return@execute // already offered

                val apkUrl = findApkUrl(releaseBody) ?: return@execute
                prefs.edit().putLong(KEY_LAST_CODE, latestCode).apply()

                main.post {
                    if (activity.isFinishing || activity.isDestroyed) return@post
                    AlertDialog.Builder(activity)
                        .setTitle("FarmComm Update Available")
                        .setMessage(
                            "A newer build (versionCode $latestCode) is available.\n\n" +
                                "Update now to get the latest fixes. " +
                                "Installing over your current build keeps your data when the signing key matches."
                        )
                        .setPositiveButton("Update") { _, _ -> downloadAndInstall(activity, apkUrl) }
                        .setNegativeButton("Later", null)
                        .show()
                }
            } catch (t: Throwable) {
                Timber.d(t, "FarmCommUpdater check failed (ignored)")
            }
        }
    }

    private fun httpGetJson(url: String): String? = try {
        val conn = URL(url).openConnection() as HttpURLConnection
        conn.connectTimeout = 8000
        conn.readTimeout = 8000
        conn.requestMethod = "GET"
        conn.setRequestProperty("Accept", "application/vnd.github+json")
        conn.setRequestProperty("User-Agent", "FarmComm-Android")
        val ok = conn.responseCode == 200
        val body = if (ok) conn.inputStream.bufferedReader().use { it.readText() } else null
        conn.disconnect()
        body
    } catch (t: Throwable) {
        Timber.d(t, "FarmCommUpdater GET failed: $url")
        null
    }

    private fun findApkUrl(releaseBody: String): String? {
        return try {
            val assets = JSONObject(releaseBody).optJSONArray("assets") ?: return null
            for (i in 0 until assets.length()) {
                val asset = assets.getJSONObject(i)
                val name = asset.optString("name").lowercase()
                if (name.endsWith(".apk")) return asset.optString("browser_download_url")
            }
            null
        } catch (t: Throwable) {
            Timber.d(t, "FarmCommUpdater asset parse failed")
            null
        }
    }

    private fun downloadAndInstall(activity: Activity, apkUrl: String) {
        executor.execute {
            try {
                val context = activity.applicationContext
                val file = File(context.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS)
                    ?: context.cacheDir, "farmcomm-update.apk")
                Timber.i("FarmCommUpdater downloading $apkUrl -> ${file.absolutePath}")

                downloadToFile(apkUrl, file)
                Timber.i("FarmCommUpdater downloaded ${file.length()} bytes")

                val canInstall = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    context.packageManager.canRequestPackageInstalls()
                } else true

                if (!canInstall) {
                    val settings = Intent(
                        Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:${context.packageName}")
                    ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    main.post { runCatching { activity.startActivity(settings) } }
                    return@execute
                }

                val uri = FileProvider.getUriForFile(
                    context,
                    "${context.packageName}.fileProvider",
                    file
                )
                val intent = Intent(Intent.ACTION_VIEW).apply {
                    setDataAndType(uri, "application/vnd.android.package-archive")
                    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                }
                main.post { runCatching { activity.startActivity(intent) }.onFailure {
                    Timber.w(it, "FarmCommUpdater install intent failed")
                } }
            } catch (t: Throwable) {
                Timber.d(t, "FarmCommUpdater install failed (ignored)")
            }
        }
    }

    private fun downloadToFile(url: String, dest: File) {
        val conn = URL(url).openConnection() as HttpURLConnection
        conn.connectTimeout = 15000
        conn.readTimeout = 30000
        conn.requestMethod = "GET"
        conn.connect()
        if (conn.responseCode !in 200..299) {
            conn.disconnect()
            throw IllegalStateException("Download HTTP ${conn.responseCode}")
        }
        val input = conn.inputStream
        val tmp = File(dest.parentFile, "${dest.name}.part")
        val output = tmp.outputStream()
        try {
            val buf = ByteArray(8192)
            while (true) {
                val n = input.read(buf)
                if (n <= 0) break
                output.write(buf, 0, n)
            }
            output.flush()
        } finally {
            input.close()
            output.close()
        }
        conn.disconnect()
        // Atomic swap so a partial download is never handed to FileProvider.
        if (!tmp.renameTo(dest)) {
            tmp.delete()
            throw IllegalStateException("Could not finalize ${dest.name}")
        }
    }
}
