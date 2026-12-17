/** Validate the sample YAML and exercise the real LibreChat agent adapter locally. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { once } from 'node:events';
import { randomUUID } from 'node:crypto';

// Keep inherited provider keys, tracing and proxy settings out of the client.
for (const name of Object.keys(process.env)) delete process.env[name];
const { parse } = await import('yaml');
const { configSchema } = await import('librechat-data-provider');
const { initializeModel, Providers } = await import('@librechat/agents');
const config = configSchema.parse(parse(readFileSync(new URL('./librechat.yaml', import.meta.url), 'utf8')));
const [endpoint] = config.endpoints.custom;
assert.equal(endpoint.name, 'DarkAPI');
assert.ok(endpoint.apiKey === 'user_provided', 'Use a per-user key placeholder');
assert.equal(endpoint.baseURL, 'https://api.darkapi.ai/v1');
assert.equal(endpoint.titleConvo, false);
assert.equal(endpoint.models.fetch, false);
assert.equal(endpoint.models.default.length, 1);
console.log('PASS LibreChat schema, user-provided key, single chat model and no automatic title');

const model = endpoint.models.default[0];
const turns = [];
const server = createServer(async (req, res) => {
  let raw = '';
  for await (const chunk of req) raw += chunk;
  const { model: received, stream } = JSON.parse(raw);
  const index = turns.length;
  turns.push({ method: req.method, path: req.url, model: received, stream: !!stream,
    expectedKey: req.headers.authorization === 'Bearer ' + keys[index],
    cleanBody: keys.every(key => !raw.includes(key)) });
  if (index >= 2) {
    res.writeHead(401, { 'content-type': 'application/json' });
    return res.end(JSON.stringify({ error: {
      message: 'Fixture rejection', type: 'authentication_error', code: 'invalid_api_key', param: null,
    } }));
  }
  const common = { id: 'chatcmpl-demo', model, created: 1750000000 };
  if (!stream) {
    res.writeHead(200, { 'content-type': 'application/json' });
    return res.end(JSON.stringify({ ...common, object: 'chat.completion', choices: [
      { index: 0, message: { role: 'assistant', content: 'local reply' }, finish_reason: 'stop' },
    ], usage: { prompt_tokens: 2, completion_tokens: 2, total_tokens: 4 } }));
  }
  res.writeHead(200, { 'content-type': 'text/event-stream' });
  for (const word of ['local', ' reply', '']) {
    const event = { ...common, object: 'chat.completion.chunk', choices: [
      { index: 0, delta: { content: word }, finish_reason: word ? null : 'stop' },
    ] };
    res.write('data: ' + JSON.stringify(event) + '\n\n');
  }
  res.end('data: [DONE]\n\n');
});
const keys = Array.from({ length: 3 }, () => 'fixture-' + randomUUID());
server.listen(0, '127.0.0.1');
await once(server, 'listening');
try {
  const local = 'http://127.0.0.1:' + server.address().port;
  const client = index => initializeModel({
    provider: Providers.OPENAI,
    clientOptions: {
      model, apiKey: keys[index], maxRetries: 0, streaming: index === 1,
      configuration: {
        baseURL: local + new URL(endpoint.baseURL).pathname,
        fetch: (url, init) => {
          assert.equal(String(url), local + '/v1/chat/completions');
          return fetch(url, { ...init, redirect: 'error' });
        },
      },
    },
  });
  const result = await client(0).invoke('local fixture');
  assert.equal(turns[0].model, 'deepseek/deepseek-v4.1-flash');
  assert.equal(result.content, 'local reply');
  console.log('PASS standard reply');
  let reply = '';
  for await (const chunk of await client(1).stream('local fixture')) reply += chunk.content;
  assert.equal(reply, 'local reply');
  console.log('PASS streamed reply');
  await assert.rejects(client(2).invoke('local fixture'), error => error.status === 401);
  assert.deepEqual(turns, [false, true, false].map(stream => ({
    method: 'POST', path: '/v1/chat/completions', model: 'deepseek/deepseek-v4.1-flash',
    stream, expectedKey: true, cleanBody: true,
  })));
  console.log('PASS HTTP 401, exact request path and model, separate credentials, no extra requests');
} finally {
  server.close();
  server.closeAllConnections();
}
