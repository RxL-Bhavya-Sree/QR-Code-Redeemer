# QR Redeemer (Flutter + Firebase)

This app scans a QR code (expects a UUID string) and validates it against **Firebase Firestore**.

## Firestore structure

Create a collection named `qrcodes`.

Each document:

- `code` (string) — the QR/UUID value
- `status` (string) — `"unused"` or `"redeemed"`
- `redeemed_at` (timestamp, optional) — set by the app when redeemed

Example documents:

```js
// collection: qrcodes
{
  "code": "2d2f3b2c-2e56-4d5b-9b6d-6f2f11d0a9d1",
  "status": "unused",
  "redeemed_at": null
}
{
  "code": "d775b83c-2d7a-4f5c-8b31-2fbc1c58a2a7",
  "status": "redeemed",
  "redeemed_at": <timestamp>
}
```

## Firebase setup (step-by-step)

### 1) Create Firebase project

- In Firebase Console, create a project
- Enable **Firestore Database** (Production/Test mode as you prefer)

### 2) Register Android app

- Add an Android app in Firebase
- Use the **Android package name** from `android/app/build.gradle.kts`:
  - `applicationId = "com.example.flutter_code"`
- Download `google-services.json`
- Place it at:
  - `android/app/google-services.json`

> Recommended: change `applicationId` to your own reverse-domain package name, then re-register that package in Firebase and download a fresh `google-services.json`.

### 3) (Recommended) Generate Firebase config for Flutter

Install the CLI (once):

```bash
dart pub global activate flutterfire_cli
```

Configure Firebase for this Flutter app:

```bash
flutterfire configure
```

This generates `lib/firebase_options.dart` (not required if you only target Android and have `google-services.json`, but strongly recommended for multi-platform).

### 4) Run the app

```bash
flutter run
```

## App logic

After scanning:

- Query Firestore: `qrcodes` where `code == <scanned>`
- If not found → **Invalid QR Code**
- If found and `status == "unused"` → transaction updates:
  - `status = "redeemed"`
  - `redeemed_at = serverTimestamp()`
  - UI shows **Access Granted**
- If already `"redeemed"` → **Already Redeemed**

## Notes

- Camera permission is declared in `android/app/src/main/AndroidManifest.xml`.
- Firestore updates are done in a transaction on the matched document to avoid double-redeeming.

# flutter_code

A new Flutter project.

## Getting Started

This project is a starting point for a Flutter application.

A few resources to get you started if this is your first Flutter project:

- [Learn Flutter](https://docs.flutter.dev/get-started/learn-flutter)
- [Write your first Flutter app](https://docs.flutter.dev/get-started/codelab)
- [Flutter learning resources](https://docs.flutter.dev/reference/learning-resources)

For help getting started with Flutter development, view the
[online documentation](https://docs.flutter.dev/), which offers tutorials,
samples, guidance on mobile development, and a full API reference.
