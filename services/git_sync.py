import re
import subprocess
from pathlib import Path


class GitSync:
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.manifest = project_root / "android_app" / "app" / "src" / "main" / "AndroidManifest.xml"

    def set_app_name(self, app_name):
        text = self.manifest.read_text()
        updated = re.sub(r'android:label="[^"]*"', f'android:label="{app_name}"', text, count=1)
        self.manifest.write_text(updated)

    def commit_and_push(self, message):
        try:
            paths = ["android_app/app/src/main/AndroidManifest.xml"]
            icon = self.project_root / "android_app" / "app" / "src" / "main" / "res" / "drawable" / "app_icon.png"
            if icon.exists():
                paths.append(str(icon.relative_to(self.project_root)))
            subprocess.run(["git", "add", *paths], cwd=self.project_root, check=True, capture_output=True, text=True)
            commit = subprocess.run(["git", "commit", "-m", message], cwd=self.project_root, capture_output=True, text=True)
            if commit.returncode != 0 and "nothing to commit" not in (commit.stdout + commit.stderr).lower():
                return {"ok": False, "message": commit.stderr[-500:]}
            push = subprocess.run(["git", "push", "origin", "main"], cwd=self.project_root, capture_output=True, text=True)
            if push.returncode != 0:
                return {"ok": False, "message": push.stderr[-500:] or push.stdout[-500:]}
            return {"ok": True, "message": "Perubahan branding sudah di-push ke GitHub."}
        except (OSError, subprocess.SubprocessError) as exc:
            return {"ok": False, "message": str(exc)}
