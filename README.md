# Nectar

A phone-first food diary. It is a single static page (`index.html`) that installs to the Home Screen, with sign-in and storage on Supabase.

## Files

- `index.html` is the whole app, markup, styles and script.
- `foods.json` is the searchable food database.
- `cities.json` is the city list the app looks places up in.
- `tools/patch.py` converts the Claude artifact version of Nectar into this standalone app.
- `vendor/supabase.js` is the Supabase client library.
- `manifest.webmanifest`, `sw.js` and `icons/` make the app installable.
- `supabase/schema.sql` creates the one table the app uses. Run it once in the Supabase SQL editor.

## Publishing

Vercel serves this folder as is, with no build step. Every push to `main` goes live.

## Sign-in

People sign in with an email and password. In Supabase, "Confirm email" is turned off so new accounts work right away.
