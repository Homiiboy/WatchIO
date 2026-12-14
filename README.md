# WatchIO v0.2.0

Phase 2: screenshot analysis via OpenAI, TMDB title matching, posters, ratings, descriptions, alternative matches and Austrian streaming providers (JustWatch via TMDB). Watchlist remains browser-local.

## Windows / PowerShell
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8080
```
Open http://127.0.0.1:8080. Do not use Live Server for analysis.

Set OPENAI_API_KEY and TMDB_READ_TOKEN (TMDB API Read Access Token, not the v3 API key). OPENAI_MODEL defaults to gpt-4.1-mini; choose an image-capable model supporting JSON mode if needed. OpenAI API billing is separate from ChatGPT subscriptions.

## Limits and privacy
12 JPEG/PNG/WebP images maximum, 10 MB per image, 40 MB total. Images are resized and re-encoded in memory before sending to OpenAI. Avoid personal or confidential screenshots. Recognition is probabilistic; TMDB matches and providers are not proof of identification or availability. Demo results are explicitly marked. No Instagram URL fetching yet.

## API
GET /api/health — configuration status
POST /api/analyze — multipart field files (repeat for multiple images).

Local development only. Before exposing publicly, implement authentication, rate limiting, reverse-proxy upload limits, quotas, privacy policy and review provider licensing. Never commit .env. TMDB attribution and JustWatch attribution are required; review commercial terms before launch.

This product uses the TMDB API but is not endorsed or certified by TMDB.
