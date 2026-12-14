# WatchIO v0.5.0

Development build, phases 1–5. Phase 6 (release and monetization) intentionally excluded.

## Windows
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# Only if .env does not already exist:
Copy-Item .env.example .env
notepad .env
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8080
```
Open http://127.0.0.1:8080. Set OPENAI_API_KEY and TMDB_READ_TOKEN in .env. OpenAI billing is separate from ChatGPT. Default model gpt-4.1-mini.

## Accounts
SQLite by default. Optional PostgreSQL: set POSTGRES_PASSWORD and DATABASE_URL in .env (URL-encode special characters in password), then docker compose up -d. Restart backend. Switching database does not migrate existing SQLite data. Register/login, seven-day revocable session tokens, scrypt password hashes, per-user watchlist and history, watched/favorite flags and a collection label per item. Guest watchlist stays local; no automatic migration.

## Social media and video
Paste captions, upload screenshots or local browser-decodable videos up to 100 MB/10 minutes. Up to eight sampled frames per video, subject to 12 images total. No audio analysis; short scenes may be missed. Source URL is reference only; Instagram/TikTok/YouTube links do not download media. Share target PWA accepts images/text/links on compatible installed browsers (primarily Chromium Android, secure context required). iOS PWA share receiving is not implemented. Shared media stays temporarily in browser Cache Storage until imported. No offline analysis.

## Mobile
React Native / Expo SDK 54 development client source in mobile/. From that directory run npm install, then npx expo install --fix and npx expo start. Use compatible Expo Go or a development build. Enter reachable backend URL under Konto; localhost on phone is not PC. For LAN testing start uvicorn on 0.0.0.0 only on a trusted isolated network; prefer HTTPS, especially for credentials. Device OS may block plain HTTP. Native share sheet receiving not implemented; use image picker or compatible PWA. No APK/IPA produced here. Native iOS build requires appropriate Apple tooling or build service.

## Privacy and release blockers
Images sent to OpenAI, metadata fetched from TMDB. Results are suggestions, not verified recognition. TMDB/JustWatch attribution and commercial licensing review required. No public deployment: authentication abuse prevention, quotas/rate limits, upload limits at proxy, email verification, password recovery, account deletion, privacy policy and security review are outstanding. Do not expose this development backend publicly. No live API/device testing performed.

This product uses the TMDB API but is not endorsed or certified by TMDB.
