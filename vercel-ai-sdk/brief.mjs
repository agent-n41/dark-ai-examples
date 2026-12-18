import { streamText } from 'ai';
import { createOpenAICompatible } from '@ai-sdk/openai-compatible';

/**
 * Server-side only. Calling this with a real key can cost money.
 * @param {string} subject A short product description.
 * @param {string} apiKey A dedicated DarkAPI key.
 * @param {typeof fetch} [transport] Injected only by the offline tests.
 */
export async function writeBrief(subject, apiKey, transport = fetch) {
  if (!subject?.trim() || !apiKey?.trim()) throw new Error('Provide a subject and key.');
  const darkapi = createOpenAICompatible({
    name: 'darkapi',
    baseURL: 'https://api.darkapi.ai/v1',
    apiKey: apiKey.trim(),
    fetch: (input, init) => transport(input, { ...init, redirect: 'error' }),
  });

  // Keep partial drafts private until the provider confirms a clean finish.
  const failed = new Error('Brief unavailable. Check usage before trying again.');
  try {
    const result = streamText({
      model: darkapi.chatModel('deepseek/deepseek-v4.1-flash'),
      system: 'Write one short product photo brief. Describe framing, background and light. Leave room for a headline. No text or logos in the scene.',
      prompt: subject.trim(),
      maxOutputTokens: 160,
      maxRetries: 0,
      timeout: 30000,
      onError() { /* Handle stream errors below without logging request details. */ },
    });
    let text = '';
    let complete = false;
    for await (const part of result.stream) {
      if (part.type === 'text-delta') text += part.text;
      if (part.type === 'error' || part.type === 'abort') throw failed;
      if (part.type === 'finish') complete = part.finishReason === 'stop';
    }
    if (!complete || !text.trim()) throw failed;
    return text.trim();
  } catch {
    throw failed;
  }
}
