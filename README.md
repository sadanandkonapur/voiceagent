# Nora.ai: Browser Voice Agent

Open the site, ask a question by voice or text, and Nora.ai explains the answer out loud. Replies come from [Groq](https://console.groq.com)'s free plan. If Groq is unavailable, Nora.ai reads a short Wikipedia intro instead.

## Run it on your computer

1. Install the packages:
   ```bash
   pip install -r requirements.txt
   ```
2. Create a free key at [console.groq.com](https://console.groq.com).
3. Put it in `voiceagent/.env` (or `.env`). Never commit this file.
   ```
   GROQ_API_KEY=your-key
   ```
4. Start the app and open http://localhost:5000:
   ```bash
   python app.py
   ```

`http://localhost:5000/health` shows `"ai_provider": "groq"` when the key is picked up. Voice input works best in Chrome or Edge.

## Deploy on Vercel

1. Push this repo to GitHub and import it at [vercel.com](https://vercel.com).
2. Add `GROQ_API_KEY` to the project's environment variables. `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN` are optional and keep conversation memory across restarts.
3. Deploy, then open `https://YOUR-PROJECT.vercel.app/health`.

## Files

- `app.py`: web server and API
- `ai_conversation.py`: Groq replies and the Wikipedia backup
- `conversation_store.py`: recent chat history
- `config.py`: settings
- `public/`: the web page

The free plan limits how many questions you can ask per minute and per day. See [Groq rate limits](https://console.groq.com/docs/rate-limits).
