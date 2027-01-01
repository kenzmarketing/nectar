# Nectar

A phone-first food diary. It is a single static page (`index.html`) that installs to the Home Screen, with sign-in and storage on Supabase.

## Files

- `index.html` is the whole app, markup, styles and script.
- `foods.json` is the searchable food database.
- `cities.json` is the city list the app looks places up in.
- `myfoods.js` adds creating your own foods and reading a nutrition label from a photo. Its text reader is in `vendor/ocr/`.
- `tools/patch.py` converts the Claude artifact version of Nectar into this standalone app.
- `vendor/supabase.js` is the Supabase client library.
- `scan.js` is the barcode scanner. It reads a barcode with the camera, looks the product up in Open Food Facts, and passes it to the app's add-food screens. Its reader is `vendor/barcode-detector.js` with `vendor/zxing_reader.wasm` (barcode-detector 3.2.6, zxing-wasm 3.1.9, MIT).
- `manifest.webmanifest`, `sw.js` and `icons/` make the app installable.
- `supabase/schema.sql` creates the one table the app uses. Run it once in the Supabase SQL editor.

## Publishing

Vercel serves this folder as is, with no build step. Every push to `main` goes live.

## Sign-in

People sign in with an email and password. In Supabase, "Confirm email" is turned off so new accounts work right away.
