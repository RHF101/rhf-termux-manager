import os
import platform
import shutil

try:
    import psutil
except ImportError:
    psutil = None


def get_device_status():
    disk = shutil.disk_usage(os.getcwd())
    result = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "hostname": platform.node(),
        "disk_total_gb": round(disk.total / 1024**3, 2),
        "disk_free_gb": round(disk.free / 1024**3, 2),
    }
    if psutil:
        result["memory_total_gb"] = round(psutil.virtual_memory().total / 1024**3, 2)
        result["memory_used_percent"] = psutil.virtual_memory().percent
    return result
