import subprocess
from config import MUMU_ADB_HOST, MUMU_ADB_PORT, ADB_PATH

adb_cmd = [ADB_PATH, "-s", f"{MUMU_ADB_HOST}:{MUMU_ADB_PORT}"]

print("Testing basic adb commands...")

# Test echo command
print("\n1. Test echo:")
result = subprocess.run(adb_cmd + ["shell", "echo", "hello world"], 
                       capture_output=True, text=True)
print(f"   rc: {result.returncode}")
print(f"   stdout: {result.stdout!r}")
print(f"   stderr: {result.stderr!r}")

# Test screencap without -p
print("\n2. Test screencap:")
result = subprocess.run(adb_cmd + ["exec-out", "screencap"], 
                       capture_output=True)
print(f"   rc: {result.returncode}")
print(f"   stdout len: {len(result.stdout)}")
print(f"   stderr: {result.stderr!r}")

# Try using different method
print("\n3. Try shell screencap > /sdcard/screen.png:")
result = subprocess.run(adb_cmd + ["shell", "screencap", "-p", "/sdcard/screen.png"],
                       capture_output=True, text=True)
print(f"   rc: {result.returncode}")
print(f"   stdout: {result.stdout!r}")
print(f"   stderr: {result.stderr!r}")

# Then pull it
print("\n4. Pull the file:")
result = subprocess.run(adb_cmd + ["pull", "/sdcard/screen.png", "test_pulled_screenshot.png"],
                       capture_output=True, text=True)
print(f"   rc: {result.returncode}")
print(f"   stdout: {result.stdout!r}")
print(f"   stderr: {result.stderr!r}")
