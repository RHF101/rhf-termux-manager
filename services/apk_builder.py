import shutil
import subprocess
from pathlib import Path


class ApkBuilder:
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.android_root = project_root / "android_app"
        self.output_dir = project_root / "data" / "builds"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def build(self, app_name):
        gradle = shutil.which("gradle") or (self.android_root / "gradlew")
        if not Path(gradle).exists() if isinstance(gradle, str) else not gradle.exists():
            return {"ok": False, "message": "Gradle belum tersedia. Pasang gradle dan Android SDK di Termux."}
        result = subprocess.run([str(gradle), "assembleDebug"], cwd=self.android_root, capture_output=True, text=True, timeout=300)
        if result.returncode != 0:
            return {"ok": False, "message": result.stderr[-1200:] or result.stdout[-1200:]}
        apk = self.android_root / "app" / "build" / "outputs" / "apk" / "debug" / "app-debug.apk"
        if not apk.exists():
            return {"ok": False, "message": "Build selesai tetapi APK tidak ditemukan."}
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in app_name).strip("_") or "rhf-app"
        target = self.output_dir / f"{safe_name}.apk"
        shutil.copy2(apk, target)
        return {"ok": True, "path": str(target), "size_bytes": target.stat().st_size}
