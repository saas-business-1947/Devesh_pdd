import os
import sys
import time
import subprocess

sys.stdout.reconfigure(encoding="utf-8")

adb_path = r"C:\Users\DEVESH\android-sdk\platform-tools\adb.exe"
apk_path = r"d:\mmmm\ExpiryGo\frontend\android\app\build\outputs\apk\debug\app-debug.apk"

def check_devices():
    if not os.path.exists(adb_path):
        return []
    try:
        proc = subprocess.run([adb_path, "devices"], capture_output=True, text=True, check=True)
        lines = proc.stdout.strip().split("\n")
        devices = []
        for line in lines[1:]:
            if line.strip():
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "device":
                    devices.append(parts[0])
        return devices
    except Exception as e:
        print(f"Error checking devices: {e}", flush=True)
        return []

def main():
    print("Starting Android APK installation and port-forwarding monitor...", flush=True)
    
    # Wait for APK to exist and be non-empty
    while True:
        if os.path.exists(apk_path) and os.path.getsize(apk_path) > 0:
            print("Detected compiled APK file.", flush=True)
            break
        print("Waiting for APK compilation to finish...", flush=True)
        time.sleep(5)

    # Poll for connected device
    device_notified = False
    while True:
        devices = check_devices()
        if devices:
            print(f"Found connected device(s): {devices}", flush=True)
            device = devices[0]
            
            # Run ADB reverse port forwarding
            print("Setting up ADB reverse port forwarding (localhost:3000 and localhost:8000)...", flush=True)
            try:
                subprocess.run([adb_path, "-s", device, "reverse", "tcp:3000", "tcp:3000"], check=True)
                subprocess.run([adb_path, "-s", device, "reverse", "tcp:8000", "tcp:8000"], check=True)
                print("ADB reverse port forwarding configured successfully.", flush=True)
            except Exception as e:
                print(f"Warning: Failed to set up port forwarding: {e}", flush=True)

            print(f"Installing APK on {device}...", flush=True)
            try:
                install_cmd = [adb_path, "-s", device, "install", "-r", apk_path]
                install_proc = subprocess.run(install_cmd, capture_output=True, text=True)
                print("ADB install output:", flush=True)
                print(install_proc.stdout, flush=True)
                print(install_proc.stderr, flush=True)
                if install_proc.returncode == 0:
                    print(f"🎉 SUCCESS: APK successfully installed on {device}!", flush=True)
                    break
                else:
                    print("Installation failed. Will retry...", flush=True)
            except Exception as e:
                print(f"Error during installation: {e}", flush=True)
        else:
            if not device_notified:
                print("No connected Android devices/emulators found.", flush=True)
                device_notified = True
        time.sleep(5)

if __name__ == "__main__":
    main()
