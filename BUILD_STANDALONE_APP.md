# Build Standalone App (No Laptop Needed)

## Overview

This guide shows you how to build a standalone APK/IPA that can be installed directly on your phone. Once built, you don't need a laptop - the app works completely on-device!

---

## Prerequisites

### 1. Install EAS CLI
```bash
npm install -g eas-cli
```

### 2. Create Expo Account (Free)
- Go to: https://expo.dev/
- Sign up for free account
- Verify email

### 3. Login to EAS
```bash
eas login
```

---

## Method 1: Build APK for Android (Recommended)

### Step 1: Navigate to App Directory
```bash
cd SpamDetectorApp
```

### Step 2: Configure EAS (First Time Only)
```bash
eas build:configure
```

This creates `eas.json` file (already created for you).

### Step 3: Build APK
```bash
eas build --platform android --profile preview
```

**Or for production:**
```bash
eas build --platform android --profile production
```

### Step 4: Wait for Build
- Build takes 10-20 minutes
- You'll get a link to download APK
- Build happens on Expo servers (cloud)

### Step 5: Download APK
1. Visit the build link provided
2. Download APK file
3. Transfer to Android phone

### Step 6: Install on Phone
1. Enable "Install from unknown sources" in phone settings
2. Open APK file
3. Install
4. App is ready! ✅

---

## Method 2: Build Locally (Faster, No Account Needed)

### For Android APK

**Step 1: Install Android Studio**
- Download: https://developer.android.com/studio
- Install Android SDK
- Set JAVA_HOME environment variable

**Step 2: Build Locally**
```bash
cd SpamDetectorApp
npx expo export:embed
npx expo prebuild
cd android
./gradlew assembleRelease
```

**Step 3: Find APK**
- Location: `android/app/build/outputs/apk/release/app-release.apk`
- Transfer to phone and install

---

## Method 3: Using Expo Build (Legacy, Still Works)

### Step 1: Install Expo CLI
```bash
npm install -g expo-cli
```

### Step 2: Login
```bash
expo login
```

### Step 3: Build APK
```bash
cd SpamDetectorApp
expo build:android -t apk
```

### Step 4: Download
- Wait for build (10-20 minutes)
- Download APK from Expo dashboard
- Install on phone

---

## Complete Step-by-Step: EAS Build (Recommended)

### 1. Install Dependencies
```bash
cd SpamDetectorApp
npm install
npm install -g eas-cli
```

### 2. Login to Expo
```bash
eas login
# Enter your Expo account credentials
```

### 3. Initialize Project (First Time)
```bash
eas build:configure
# Select Android
# Select preview profile
```

### 4. Build APK
```bash
eas build --platform android --profile preview
```

**What happens:**
- Code is uploaded to Expo servers
- Build happens in cloud
- You get download link
- No laptop needed after download!

### 5. Download and Install
1. Check email or Expo dashboard for build link
2. Download APK file
3. Transfer to Android phone (USB, email, cloud)
4. Install APK
5. App works completely offline! ✅

---

## For iOS (Mac Required)

### Step 1: Install Xcode
- Download from Mac App Store
- Install Xcode Command Line Tools

### Step 2: Build IPA
```bash
cd SpamDetectorApp
eas build --platform ios --profile preview
```

### Step 3: Install
- Download IPA
- Install via TestFlight or direct install
- Requires Apple Developer account ($99/year)

---

## Verify Model is Bundled

### Check Before Building
```bash
# Verify model file exists
ls -la SpamDetectorApp/assets/models/model_data.json
```

### Check After Building
1. Install APK on phone
2. Open app
3. Check "Mobile Model Info" card
4. Should show "✅ Loaded"

---

## Testing Standalone App

### Test 1: Offline Functionality
1. Turn off internet
2. Open app
3. Test spam detection
4. Should work! ✅

### Test 2: No Server Needed
1. Don't start any server
2. Open app
3. Test all features
4. Should work! ✅

### Test 3: Model Loading
1. Open app
2. Check model info
3. Should show model details
4. Status: "✅ Loaded"

---

## Troubleshooting

### Issue: Build Fails

**Solutions:**
1. Check `app.json` is valid
2. Verify `assets/models/model_data.json` exists
3. Check `eas.json` configuration
4. Review build logs on Expo dashboard

### Issue: Model Not Found in App

**Solutions:**
1. Verify model file in `assets/models/`
2. Check `app.json` includes `assets/models/**/*` in `assetBundlePatterns`
3. Rebuild app
4. Check console logs

### Issue: APK Too Large

**Solutions:**
1. Model is only 3.52 KB (negligible)
2. Check for unnecessary dependencies
3. Use `expo optimize` to reduce assets
4. APK should be ~10-15 MB total

### Issue: Installation Blocked

**Solutions:**
1. Enable "Install from unknown sources"
2. Settings → Security → Unknown sources → Enable
3. Or use ADB: `adb install app.apk`

---

## Build Configuration Files

### `eas.json` (Already Created)
```json
{
  "build": {
    "preview": {
      "android": {
        "buildType": "apk"
      }
    }
  }
}
```

### `app.json` (Already Updated)
- Includes model files in `assetBundlePatterns`
- Configured for Android and iOS
- Ready for building

---

## Quick Commands Reference

```bash
# Install EAS CLI
npm install -g eas-cli

# Login
eas login

# Configure (first time)
eas build:configure

# Build APK
eas build --platform android --profile preview

# Build for production
eas build --platform android --profile production

# Check build status
eas build:list

# Download build
eas build:download [build-id]
```

---

## After Building

### What You Get
- ✅ Standalone APK/IPA file
- ✅ No laptop needed
- ✅ Works completely offline
- ✅ Model bundled in app
- ✅ Install on any compatible device

### Distribution Options
1. **Direct Install**: Transfer APK and install
2. **Google Play Store**: Upload APK (requires developer account)
3. **Internal Testing**: Share APK with testers
4. **Email/Cloud**: Send APK via email or cloud storage

---

## Summary

**To Build Standalone App:**

1. **Install EAS CLI**: `npm install -g eas-cli`
2. **Login**: `eas login`
3. **Build**: `eas build --platform android --profile preview`
4. **Download**: Get APK from Expo dashboard
5. **Install**: Transfer to phone and install
6. **Done**: App works without laptop! ✅

**Result:**
- ✅ No laptop needed after installation
- ✅ Works completely offline
- ✅ Model bundled in app
- ✅ Standalone app ready!

---

## Next Steps

1. Build the APK using EAS
2. Download and install on phone
3. Test offline functionality
4. Share with others if needed

**Your app will be completely standalone - no laptop required!** 🚀


