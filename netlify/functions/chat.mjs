/* Netlify: the assistant at /api/chat. */
import { chat } from '../../server/assistant.mjs';

export default (request) => chat(request, process.env);
export const config = { path: '/api/chat', rateLimit: { windowLimit: 10, windowSize: 60, aggregateBy: ['ip', 'domain'] } };
