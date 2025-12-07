# Build APK - Step by Step Instructions

## Quick Steps to Build Standalone APK

### Step 1: Install EAS CLI
```bash
npm install -g eas-cli
```

### Step 2: Navigate to App
```bash
cd SpamDetectorApp
```

### Step 3: Login to Expo
```bash
eas login
```
(If you don't have account, sign up at https://expo.dev - it's free!)

### Step 4: Build APK
```bash
eas build --platform android --profile preview
```

### Step 5: Wait & Download
- Wait 10-20 minutes for build
- Get download link in terminal or email
- Download APK file

### Step 6: Install on Phone
1. Transfer APK to phone (USB, email, cloud)
2. Enable "Install from unknown sources" in phone settings
3. Open APK file
4. Install
5. Done! ✅

---

## That's It!

Your app is now standalone - no laptop needed after installation!

---

## Alternative: Build Locally (No Account Needed)

If you don't want to use Expo account:

```bash
cd SpamDetectorApp
npx expo prebuild
cd android
./gradlew assembleRelease
```

APK will be in: `android/app/build/outputs/apk/release/app-release.apk`

---

## Need Help?

See `BUILD_STANDALONE_APP.md` for detailed instructions.


