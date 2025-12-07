# Build APK - Manual Steps (You Need to Run)

## Current Status

✅ EAS CLI is installed
❌ Not logged in to Expo
⚠️ Need your input to proceed

---

## Option 1: Use EAS Build (Cloud - Recommended)

### Step 1: Create Expo Account (If Needed)
1. Go to: https://expo.dev/signup
2. Sign up with your email
3. Verify email

### Step 2: Login
Open terminal in `SpamDetectorApp` folder and run:
```bash
eas login
```
Enter your Expo account credentials when prompted.

### Step 3: Build APK
```bash
npm run build:android
```

### Step 4: Wait & Download
- Wait 10-20 minutes
- Get download link
- Download APK

---

## Option 2: Local Build (No Account Needed)

### Prerequisites
1. **Install Android Studio**
   - Download: https://developer.android.com/studio
   - Install Android SDK
   - Set up environment variables

2. **Install Java JDK**
   - Download: https://www.oracle.com/java/technologies/downloads/
   - Install JDK 17 or higher

### Build Steps

**Step 1: Generate Native Code**
```bash
cd SpamDetectorApp
npx expo prebuild --clean
```
(Answer 'Y' when asked about uncommitted changes)

**Step 2: Build APK**
```bash
cd android
./gradlew assembleRelease
```

**For Windows (PowerShell):**
```bash
cd android
.\gradlew.bat assembleRelease
```

**Step 3: Find APK**
- Location: `android/app/build/outputs/apk/release/app-release.apk`
- Transfer to phone and install

---

## Option 3: Use Expo Build (Simpler, But Requires Account)

### Step 1: Install Expo CLI
```bash
npm install -g expo-cli
```

### Step 2: Login
```bash
expo login
```

### Step 3: Build
```bash
expo build:android -t apk
```

### Step 4: Download
- Wait for build
- Download from Expo dashboard

---

## Quick Decision Guide

**Choose EAS Build if:**
- ✅ You have/want Expo account
- ✅ Want cloud build (no local setup)
- ✅ Want easiest method

**Choose Local Build if:**
- ✅ Don't want to create account
- ✅ Have Android Studio installed
- ✅ Want to build locally

**Choose Expo Build if:**
- ✅ Have Expo account
- ✅ Want legacy method
- ✅ Already familiar with Expo

---

## Recommended: EAS Build

**Just 3 commands:**
```bash
# 1. Login (create account at expo.dev first)
eas login

# 2. Build
npm run build:android

# 3. Download APK when done
```

---

## What I've Done For You

✅ Installed EAS CLI
✅ Configured `app.json` for model bundling
✅ Created `eas.json` build config
✅ Added build scripts to `package.json`
✅ Verified model file exists

**You just need to:**
1. Create Expo account (if using EAS)
2. Login: `eas login`
3. Build: `npm run build:android`

---

## Need Help?

- **EAS Build Docs**: https://docs.expo.dev/build/introduction/
- **Local Build Docs**: https://docs.expo.dev/workflow/prebuild/
- **Expo Account**: https://expo.dev/

**Everything is ready - just need your login credentials!** 🚀


