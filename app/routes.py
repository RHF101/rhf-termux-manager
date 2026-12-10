from pathlib import Path
from flask import jsonify, redirect, render_template, request, send_file, url_for
from PIL import Image

from services.apk_builder import ApkBuilder
from services.device import get_device_status
from services.github_actions import GitHubActions
from services.git_sync import GitSync
from services.solana import SolanaVerifier
from services.storage import JsonStore


def format_size(size):
    if size is None:
        return "0 B"
    size = float(size)
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024 or unit == "GB":
            return f"{size:.2f} {unit}"
        size /= 1024


def register_routes(app, settings):
    store = JsonStore(settings.data_dir)
    verifier = SolanaVerifier(settings.solana_rpc_url, settings.solana_recipient, settings.price_lamports)
    actions = GitHubActions()
    git_sync = GitSync(Path(app.root_path).parent)

    @app.get("/")
    def index():
        return render_template("dashboard.html", app_name=store.settings().get("app_name", settings.app_name), price=settings.sol_price_sol, recipient=settings.solana_recipient)

    @app.get("/api/status")
    def status():
        return jsonify({"device": get_device_status(), "settings": store.settings(), "activity": store.activity(), "payment_price_sol": settings.sol_price_sol, "recipient": settings.solana_recipient})

    @app.get("/api/actions")
    def actions_status():
        return jsonify(actions.latest_runs())

    @app.post("/api/settings")
    def save_settings():
        payload = request.get_json(silent=True) or {}
        name = str(payload.get("app_name", "")).strip()[:80]
        unit = str(payload.get("file_size_unit", "MB")).upper()
        try:
            file_size = max(0, float(payload.get("file_size", 0)))
        except (TypeError, ValueError):
            file_size = 0
        if not name or unit not in {"MB", "GB"}:
            return jsonify({"error": "Nama aplikasi dan unit ukuran wajib valid."}), 400
        saved = store.save_settings({"app_name": name, "file_size": file_size, "file_size_unit": unit})
        git_sync.set_app_name(name)
        sync = git_sync.commit_and_push("Update app name")
        store.log("settings.updated", name)
        saved["sync"] = sync
        return jsonify(saved)

    @app.post("/api/icon")
    def upload_icon():
        uploaded = request.files.get("icon")
        if not uploaded or not uploaded.filename:
            return jsonify({"error": "Pilih file PNG atau JPG."}), 400
        try:
            image = Image.open(uploaded.stream).convert("RGBA")
            if image.width < 48 or image.height < 48 or image.width > 2048 or image.height > 2048:
                return jsonify({"error": "Ikon harus berukuran 48–2048 px."}), 400
            icon_path = settings.data_dir / "app_icon.png"
            image.save(icon_path, format="PNG", optimize=True)
            target = Path(app.root_path).parent / "android_app" / "app" / "src" / "main" / "res" / "drawable" / "app_icon.png"
            image.save(target, format="PNG", optimize=True)
            manifest = target.parents[2] / "AndroidManifest.xml"
            text = manifest.read_text()
            text = text.replace('android:icon="@drawable/ic_launcher"', 'android:icon="@drawable/app_icon"')
            manifest.write_text(text)
            sync = GitSync(Path(app.root_path).parent).commit_and_push("Update app icon")
            store.log("icon.updated", uploaded.filename)
            return jsonify({"ok": sync.get("ok", False), "message": "Ikon proyek diperbarui. " + sync.get("message", "")})
        except Exception as exc:
            return jsonify({"error": f"File ikon tidak valid: {exc}"}), 400

    @app.post("/api/build-apk")
    def build_apk():
        saved = store.settings()
        result = actions.dispatch_build("main", saved.get("file_size", 0), saved.get("file_size_unit", "MB"))
        store.log("apk.build.github_actions", result.get("message", result.get("error", "failed")))
        return jsonify(result), 202 if result.get("ok") else 503

    @app.post("/api/payment/verify")
    def verify_payment():
        payload = request.get_json(silent=True) or {}
        signature = str(payload.get("signature", "")).strip()
        result = verifier.verify(signature)
        payment = {**result, "signature": signature}
        store.save_payment(signature or "unknown", payment)
        store.log("payment." + result["status"].lower(), signature[:16])
        return jsonify(payment)

    @app.get("/download/<path:filename>")
    def download(filename):
        path = settings.data_dir / "builds" / filename
        if not path.is_file() or path.parent != (settings.data_dir / "builds"):
            return jsonify({"error": "File tidak ditemukan."}), 404
        return send_file(path, as_attachment=True)
