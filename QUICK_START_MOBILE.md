# Quick Start: Run App on Mobile

## Fastest Way (5 Minutes) ⚡

### Step 1: Install Expo Go
- **Android**: Google Play Store → Search "Expo Go" → Install
- **iOS**: App Store → Search "Expo Go" → Install

### Step 2: Start Server
```bash
cd SpamDetectorApp
npm install
npm start
```

### Step 3: Scan QR Code
1. Open Expo Go app on phone
2. Scan QR code from terminal
3. App loads! ✅

### Step 4: Test
- Turn off internet
- Enter SMS message
- Click "Detect Spam"
- Works offline! ✅

---

## That's It! 🎉

Your app is now running on your phone and works completely offline!

---

## Troubleshooting

**Can't scan QR code?**
- Make sure phone and computer on same WiFi
- Or use: `npx expo start --tunnel`

**App not loading?**
- Check phone and computer on same network
- Restart Expo Go app
- Clear cache: `npx expo start -c`

**Model not working?**
- Check `assets/models/model_data.json` exists
- Rebuild: `npm run android` or `npm run ios`

---

## Full Guide

See `SpamDetectorApp/HOW_TO_RUN_ON_MOBILE.md` for detailed instructions.


