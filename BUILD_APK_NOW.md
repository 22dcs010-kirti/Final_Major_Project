# Build APK Now - Simple Instructions

## ✅ Everything is Configured!

I've set up all the configuration files. Now just follow these steps:

---

## Step 1: Install EAS CLI

Open terminal and run:
```bash
npm install -g eas-cli
```

---

## Step 2: Navigate to App Folder

```bash
cd SpamDetectorApp
```

---

## Step 3: Login to Expo (Free Account)

```bash
eas login
```

**If you don't have account:**
1. Go to: https://expo.dev/
2. Sign up (free)
3. Then run `eas login`

---

## Step 4: Build APK

```bash
npm run build:android
```

**Or directly:**
```bash
eas build --platform android --profile preview
```

---

## Step 5: Wait for Build

- Build takes 10-20 minutes
- Happens on Expo cloud servers
- You'll get a link when done

---

## Step 6: Download APK

1. Check terminal for download link
2. Or check email
3. Or visit: https://expo.dev/accounts/[your-username]/builds
4. Download APK file

---

## Step 7: Install on Phone

1. **Transfer APK to phone:**
   - USB cable
   - Email to yourself
   - Cloud storage (Google Drive, etc.)

2. **Enable installation:**
   - Settings → Security → Unknown sources → Enable
   - (Or Settings → Apps → Special access → Install unknown apps)

3. **Install:**
   - Open APK file
   - Tap "Install"
   - Done! ✅

---

## Step 8: Test

1. Open app on phone
2. Turn off internet
3. Test spam detection
4. Should work perfectly offline! ✅

---

## Alternative: Build Locally (No Account Needed)

If you don't want to create Expo account:

### Prerequisites:
1. Install Android Studio
2. Install Android SDK

### Build:
```bash
cd SpamDetectorApp
npm run build:local
```

APK will be in: `android/app/build/outputs/apk/release/app-release.apk`

---

## What You Get

✅ **Standalone APK file**
✅ **No laptop needed after installation**
✅ **Works completely offline**
✅ **Model bundled in app (3.52 KB)**
✅ **Install on any Android phone**

---

## Quick Commands

```bash
# Install EAS
npm install -g eas-cli

# Login
eas login

# Build APK
npm run build:android

# Check build status
eas build:list
```

---

## Troubleshooting

**Build fails?**
- Check you're logged in: `eas whoami`
- Verify `app.json` and `eas.json` exist
- Check build logs on Expo dashboard

**Can't install APK?**
- Enable "Unknown sources" in phone settings
- Try different file transfer method
- Check APK file is not corrupted

**Model not working?**
- Verify `assets/models/model_data.json` exists
- Rebuild app
- Check console logs

---

## Summary

**Just 4 commands:**
1. `npm install -g eas-cli`
2. `cd SpamDetectorApp`
3. `eas login`
4. `npm run build:android`

**Then:**
- Download APK
- Install on phone
- Done! ✅

**No laptop needed after installation!** 🚀


