# Deployment Guide - Private Wealth Manager

## 🏗️ Environment Requirements
To compile the Private Wealth Manager for Android, the following dependencies are required on the host build machine (macOS/Linux):

- **Python**: 3.7+
- **Java**: OpenJDK 17 (Targeting Android API 33)
- **NDK**: Android NDK r25b
- **Build System**: Buildozer 1.5.0+

---

## ⚙️ Environment Configuration
The following environment variables must be exported before initiating a build to ensure the specialized cross-compilation toolchain functions correctly:

```bash
# Path to OpenJDK 17
export JAVA_HOME="/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home"

# Update PATH to include local Python binaries and JDK
export PATH="/Users/aman/Library/Python/3.14/bin:$JAVA_HOME/bin:$PATH"

# SSL Certificate Paths (required for downloading Android dependencies)
export SSL_CERT_FILE="/opt/homebrew/etc/openssl@3/cert.pem"
export SSL_CERT_DIR="/opt/homebrew/etc/openssl@3/certs"
```

---

## 🚀 Build & Deployment Process

### 1. Initializing Buildozer
The project uses `buildozer.spec` to manage packaging. If starting from scratch, run:
```bash
buildozer init
```

### 2. Standard Build & Push
To compile the debug APK, transfer it to a connected Android device, and launch the app automatically:
```bash
buildozer android debug deploy run
```

### 3. Force Rebuild (Clean Build)
If UI changes are not reflecting on the device, clear existing artifacts and rebuild:
```bash
rm -rf bin/*
buildozer android debug deploy run
```

---

## 🔗 Version Control & GitHub
The application is tracked at `https://github.com/amaniift/PrivateWealthManager`. 

### Pushing Updates
```bash
git add .
git commit -m "docs: Comprehensive documentation suite update"
git push origin main
```

---

## 🪟 Building on Windows
Buildozer is natively designed for Linux. To build on Windows, you must use **WSL2 (Windows Subsystem for Linux)**.

### 1. Initial Setup
1. Install WSL2 and Ubuntu (from the Microsoft Store).
2. Open Ubuntu and update your packages:
   ```bash
   sudo apt update && sudo apt upgrade
   ```

### 2. Dependencies
Install the required build tools within your WSL instance:
```bash
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
```

### 3. ADB Integration
To deploy from WSL to a physical device:
1. Ensure ADB is installed on both Windows and WSL.
2. The ADB versions **must match**. It is recommended to use the Windows ADB and link it in WSL:
   ```bash
   # In WSL
   export PATH=$PATH:/mnt/c/Users/<YourUser>/AppData/Local/Android/Sdk/platform-tools
   ```

---

## 🛠️ Troubleshooting
| Issue | Potential Cause | Resolution |
| :--- | :--- | :--- |
| `Cannot find module kivymd` | IDE Linting Error | Disregard; these are false positives in the cross-compiled Kivy environment. |
| `Command adb not found` | PATH issues | Ensure Android SDK platform-tools are in your Shell `PATH`. |
| `Java version mismatch` | Incorrect JDK | Run `java -version` to confirm OpenJDK 17 is active. |
| `WSL ADB Connection` | Version Mismatch | Run `adb kill-server` on both Windows and WSL, then start on Windows first. |

---

## 📡 Monitoring Logs
To monitor the real-time Python output from the Android device for debugging:
```bash
buildozer android logcat | grep "WealthMgr"
```
