import os
import shutil
import subprocess

import requests


class GitHubActions:
    def __init__(self, repository=None, token=None, timeout=10):
        self.repository = repository or os.getenv("GITHUB_REPOSITORY", "RHF101/rhf-termux-manager")
        self.token = token or os.getenv("GITHUB_TOKEN", "") or self._gh_token()
        self.timeout = timeout

    @staticmethod
    def _gh_token():
        if not shutil.which("gh"):
            return ""
        try:
            result = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=5)
            return result.stdout.strip() if result.returncode == 0 else ""
        except (OSError, subprocess.SubprocessError):
            return ""

    def dispatch_build(self, ref="main"):
        gh = shutil.which("gh")
        if gh:
            try:
                result = subprocess.run(
                    [gh, "workflow", "run", "build-apk.yml", "--repo", self.repository, "--ref", ref],
                    capture_output=True,
                    text=True,
                    timeout=20,
                )
                if result.returncode == 0:
                    return {"ok": True, "message": "Build APK dikirim ke GitHub Actions.", "repository": self.repository, "ref": ref}
                cli_error = (result.stderr or result.stdout).strip()[-500:]
            except (OSError, subprocess.SubprocessError) as exc:
                cli_error = str(exc)
        else:
            cli_error = "Perintah gh tidak ditemukan."
        if not self.token:
            return {"ok": False, "error": f"GitHub menolak dispatch: {cli_error} Jalankan gh auth status."}
        url = f"https://api.github.com/repos/{self.repository}/actions/workflows/build-apk.yml/dispatches"
        headers = {"Accept": "application/vnd.github+json", "Authorization": f"Bearer {self.token}", "X-GitHub-Api-Version": "2022-11-28"}
        try:
            response = requests.post(url, headers=headers, json={"ref": ref}, timeout=self.timeout)
            if response.status_code == 204:
                return {"ok": True, "message": "Build APK dikirim ke GitHub Actions.", "repository": self.repository, "ref": ref}
            return {"ok": False, "error": f"GitHub menolak dispatch ({response.status_code}): {response.text[:300]} CLI: {cli_error}"}
        except requests.RequestException as exc:
            return {"ok": False, "error": f"Tidak bisa menghubungi GitHub: {exc}"}

    def latest_runs(self, limit=5):
        url = f"https://api.github.com/repos/{self.repository}/actions/runs"
        headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        try:
            response = requests.get(url, headers=headers, params={"per_page": limit}, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            runs = []
            for run in data.get("workflow_runs", [])[:limit]:
                status = run.get("status") or "unknown"
                conclusion = run.get("conclusion") or ""
                progress = 100 if status == "completed" else 65 if status == "in_progress" else 20
                runs.append({
                    "id": run.get("id"),
                    "name": run.get("name"),
                    "status": status,
                    "conclusion": conclusion,
                    "progress": progress,
                    "branch": run.get("head_branch"),
                    "sha": (run.get("head_sha") or "")[:7],
                    "event": run.get("event"),
                    "created_at": run.get("created_at"),
                    "updated_at": run.get("updated_at"),
                    "url": run.get("html_url"),
                })
            return {"ok": True, "repository": self.repository, "runs": runs}
        except requests.RequestException as exc:
            return {"ok": False, "repository": self.repository, "runs": [], "error": str(exc)}
