import os
import sys
import zipfile
import subprocess
import shutil

sys.stdout.reconfigure(encoding="utf-8")

sdk_dir = r"C:\Users\DEVESH\android-sdk"
zip_path = os.path.join(sdk_dir, "cmdline-tools.zip")
temp_extract = os.path.join(sdk_dir, "temp_extract")
latest_dir = os.path.join(sdk_dir, "cmdline-tools", "latest")

# 1. Ensure directory
if not os.path.exists(sdk_dir):
    os.makedirs(sdk_dir)

# Define common environment variables
env = os.environ.copy()
env["JAVA_HOME"] = r"C:\Users\DEVESH\.p2\pool\plugins\org.eclipse.justj.openjdk.hotspot.jre.full.win32.x86_64_23.0.1.v20241024-1700\jre"
env["ANDROID_HOME"] = sdk_dir

# 2. Download tools using curl.exe for robustness and speed
# Check if tools are already extracted to avoid duplicate downloads
if not os.path.exists(latest_dir):
    url = "https://dl.google.com/android/repository/commandlinetools-win-11076708_latest.zip"
    print(f"Downloading Android Command Line Tools from {url} using curl...", flush=True)
    curl_cmd = ["curl.exe", "-L", "-o", zip_path, url]
    download_proc = subprocess.run(curl_cmd, capture_output=True, text=True)
    if download_proc.returncode != 0:
        print(f"Error: curl download failed: {download_proc.stderr}", flush=True)
        sys.exit(1)
    print("Download complete.", flush=True)

    # 3. Extract tools
    print("Extracting ZIP file...", flush=True)
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(temp_extract)
    print("Extraction complete.", flush=True)

    # 4. Rearrange folders into <ANDROID_HOME>/cmdline-tools/latest/...
    print("Configuring directory structure...", flush=True)
    if os.path.exists(latest_dir):
        shutil.rmtree(latest_dir)
    os.makedirs(os.path.dirname(latest_dir), exist_ok=True)
    shutil.move(os.path.join(temp_extract, "cmdline-tools"), latest_dir)

    # Cleanup
    os.remove(zip_path)
    shutil.rmtree(temp_extract)
    print("Command Line Tools configured successfully.", flush=True)
else:
    print("Command Line Tools already configured.", flush=True)

# 5. Run sdkmanager to install platform-tools, platforms;android-34, build-tools;34.0.0
sdkmanager = os.path.join(latest_dir, "bin", "sdkmanager.bat")
cmd = [
    sdkmanager,
    f"--sdk_root={sdk_dir}",
    "platform-tools",
    "platforms;android-34",
    "build-tools;34.0.0"
]

print("Installing Android SDK packages (platform-tools, platforms;android-34, build-tools;34.0.0)...", flush=True)
proc = subprocess.Popen(
    cmd,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    env=env,
    text=True
)

# sdkmanager asks to accept license (y/N). Send 'y' to stdin when prompted.
try:
    stdout_data, _ = proc.communicate(input="y\ny\ny\ny\ny\ny\ny\n", timeout=180)
    print("sdkmanager output:", flush=True)
    print(stdout_data, flush=True)
except subprocess.TimeoutExpired:
    proc.kill()
    print("Error: sdkmanager installation timed out.", flush=True)
    sys.exit(1)

if proc.returncode != 0:
    print(f"Error: sdkmanager failed with exit code {proc.returncode}", flush=True)
    sys.exit(1)

print("Android SDK packages installed successfully.", flush=True)

# 6. Run Gradle build
gradlew = r"d:\mmmm\ExpiryGo\frontend\android\gradlew.bat"
android_project_dir = r"d:\mmmm\ExpiryGo\frontend\android"

print("Compiling Android App via Gradle (assembleDebug)...", flush=True)
build_proc = subprocess.Popen(
    [gradlew, "clean", "assembleDebug"],
    cwd=android_project_dir,
    env=env,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True
)

for line in build_proc.stdout:
    print(line, end="", flush=True)

build_proc.wait()

if build_proc.returncode != 0:
    print(f"Error: Gradle compilation failed with exit code {build_proc.returncode}", flush=True)
    sys.exit(1)

print("\n🎉 SUCCESS! Android debug APK compiled successfully.", flush=True)
apk_path = os.path.join(android_project_dir, "app", "build", "outputs", "apk", "debug", "app-debug.apk")
if os.path.exists(apk_path):
    print(f"APK generated at: {apk_path}", flush=True)
else:
    print("Warning: APK could not be found at target path.", flush=True)
