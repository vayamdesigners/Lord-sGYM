/* Cloudflare: serves the website, and the assistant at /api/chat. */
import { chat } from './assistant.mjs';

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== '/api/chat') return env.ASSETS.fetch(request);
    const who = request.headers.get('CF-Connecting-IP') || 'unknown';
    for (const [limit, key] of [[env.CHAT_PER_VISITOR, who], [env.CHAT_EVERYONE, 'all']]) {
      if (limit && !(await limit.limit({ key })).success) return new Response('{"error":"busy"}', { status: 429, headers: { 'Content-Type': 'application/json' } });
    }
    return chat(request, env);
  },
};
