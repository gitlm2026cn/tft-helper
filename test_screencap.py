import sys
import subprocess
from io import BytesIO
from config import MUMU_ADB_HOST, MUMU_ADB_PORT, ADB_PATH
import os

def test_screencap():
    print("Testing screencap output formats...")
    
    adb_cmd = [ADB_PATH, "-s", f"{MUMU_ADB_HOST}:{MUMU_ADB_PORT}"]
    
    # 1. 尝试 PNG 格式 (-p)
    print("\n1. Trying PNG format (-p)...")
    try:
        result = subprocess.run(adb_cmd + ["exec-out", "screencap", "-p"], capture_output=True, timeout=10)
        if result.returncode == 0:
            with open("test_screenshot_png.png", "wb") as f:
                f.write(result.stdout)
            print(f"   ✓ Saved to test_screenshot_png.png (size: {len(result.stdout)} bytes)")
            print(f"   First 16 bytes: {result.stdout[:16].hex()}")
    except Exception as e:
        print(f"   ✗ Failed: {e}")
    
    # 2. 尝试原始格式
    print("\n2. Trying raw format...")
    try:
        result = subprocess.run(adb_cmd + ["exec-out", "screencap"], capture_output=True, timeout=10)
        if result.returncode == 0:
            with open("test_screenshot_raw.bin", "wb") as f:
                f.write(result.stdout)
            print(f"   ✓ Saved to test_screenshot_raw.bin (size: {len(result.stdout)} bytes)")
            print(f"   First 32 bytes: {result.stdout[:32].hex()}")
            print(f"   Size info:")
            print(f"     Possible 1280x720 RGBA: {1280*720*4} bytes")
            print(f"     Possible 1920x1080 RGBA: {1920*1080*4} bytes")
            print(f"     Our size: {len(result.stdout)} bytes")
    except Exception as e:
        print(f"   ✗ Failed: {e}")

test_screencap()
