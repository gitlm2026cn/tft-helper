"""ADB 截图模块 — 从 MuMu 模拟器获取画面。

截图策略（两种方法，自动 fallback）:
  1. exec-out screencap -p: 直接通过 ADB 读取 PNG 流，最快
  2. shell screencap + pull: 先写入 sdcard 再 pull，兼容性最好

设备发现优先级: config 配置 > adb devices 自动发现 > emulator-5554
"""

import subprocess
import os
import tempfile
import numpy as np
import cv2
from PIL import Image
from config import ADB_PATH, MUMU_ADB_HOST, MUMU_ADB_PORT

# 模块级缓存：设备不会在运行时变化
_cached_device: str | None = None


def _get_adb_device() -> str:
    """获取 ADB 设备名（优先 config 配置，自动发现作为 fallback，结果缓存）"""
    global _cached_device
    if _cached_device is not None:
        return _cached_device

    # 优先使用 config 中配置的设备
    config_device = f"{MUMU_ADB_HOST}:{MUMU_ADB_PORT}"
    try:
        proc = subprocess.run(
            [ADB_PATH, "-s", config_device, "shell", "echo", "ok"],
            capture_output=True, timeout=5,
        )
        if proc.returncode == 0:
            _cached_device = config_device
            return _cached_device
    except Exception:
        pass

    # Fallback: 自动发现第一个可用设备
    try:
        proc = subprocess.run([ADB_PATH, "devices"], capture_output=True, text=True, timeout=5)
        for line in proc.stdout.splitlines()[1:]:
            parts = line.strip().split()
            if len(parts) >= 2 and parts[1] == "device":
                _cached_device = parts[0]
                print(f"[ADB] 配置设备 {config_device} 不可用，自动发现: {_cached_device}")
                return _cached_device
    except Exception:
        pass

    # 最后回退到 emulator-5554
    _cached_device = "emulator-5554"
    print(f"[ADB] 警告: 未找到可用设备，回退到 {_cached_device}")
    return _cached_device


def _run_adb(args: list[str], timeout: float = 10, check: bool = True) -> bytes:
    """执行单次 ADB 命令，返回 stdout 字节。

    Args:
        args:    ADB 子命令参数列表，如 ["shell", "screencap", "-p"]
        timeout: 超时秒数
        check:   True 时非零退出码抛出 RuntimeError；False 静默返回

    Returns:
        命令的 stdout 原始字节
    """
    device = _get_adb_device()
    cmd = [ADB_PATH, "-s", device] + args
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=timeout)
        if check and proc.returncode != 0:
            stderr = proc.stderr.decode('utf-8', errors='replace') if proc.stderr else "unknown error"
            raise RuntimeError(f"ADB: {stderr}")
        return proc.stdout
    except FileNotFoundError:
        raise RuntimeError(
            f"找不到 adb: {ADB_PATH}\n"
            "请确认 MuMu 模拟器已安装，或修改 config.ADB_PATH"
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("ADB 超时，请检查模拟器是否运行")


def capture_screen() -> np.ndarray:
    """截取模拟器画面，返回 BGR 格式 numpy 数组 (H×W×3)。

    先尝试 exec-out 直读 PNG 流，失败则回退到 shell+pull。
    两种方法都失败时抛出 RuntimeError，附带所有错误信息。
    """
    local_path = os.path.join(tempfile.gettempdir(), "tft_helper_screenshot.png")
    errors: list[str] = []

    # ── 方法 1: exec-out screencap -p ──
    # 通过 ADB exec-out 直接在 stdout 获取 PNG 二进制流，无需落盘到模拟器
    try:
        raw_data = _run_adb(["exec-out", "screencap", "-p"], timeout=5, check=False)
        if len(raw_data) > 100:
            with open(local_path, 'wb') as f:
                f.write(raw_data)
            try:
                img = Image.open(local_path)
                rgb = np.array(img.convert("RGB"))
                return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
            except Exception as e:
                errors.append(f"exec-out parse: {e}")
    except Exception as e:
        errors.append(f"exec-out: {e}")

    # ── 方法 2: shell screencap + pull ──
    # 先写入模拟器 sdcard 再 pull 到本地，兼容不支持 exec-out 的老版本
    try:
        _run_adb(["shell", "screencap", "-p", "/sdcard/tft_screenshot_temp.png"], timeout=5, check=False)
        _run_adb(["pull", "/sdcard/tft_screenshot_temp.png", local_path], timeout=5)

        if os.path.exists(local_path) and os.path.getsize(local_path) > 100:
            img = Image.open(local_path)
            rgb = np.array(img.convert("RGB"))
            return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        else:
            errors.append("shell+pull: file empty or missing")
    except Exception as e:
        errors.append(f"shell+pull: {e}")
    finally:
        # 清理 sdcard 上的临时文件
        try:
            _run_adb(["shell", "rm", "-f", "/sdcard/tft_screenshot_temp.png"], timeout=3, check=False)
        except Exception:
            pass
        # 清理本地临时文件
        try:
            if os.path.exists(local_path):
                os.remove(local_path)
        except Exception:
            pass

    raise RuntimeError(f"截图失败: {'; '.join(errors)}")


def connect_adb() -> bool:
    """连接 MuMu，返回是否成功"""
    try:
        device = _get_adb_device()
        _run_adb(["shell", "echo", "ok"], timeout=5)
        print(f"[ADB] 已连接 {device}")
        return True
    except Exception as e:
        print(f"[ADB] 连接失败: {e}")
        return False
