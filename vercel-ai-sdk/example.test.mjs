import { test } from 'node:test';
import assert from 'node:assert/strict';
import { writeBrief } from './brief.mjs';

const key = 'fixture-key';
const idea = 'A white stoneware mug, early light.';
const event = (content, stop = null) => 'data: ' + JSON.stringify({
  id: 'mock', model: 'deepseek/deepseek-v4.1-flash', created: 1,
  object: 'chat.completion.chunk',
  choices: [{index: 0, delta: {content}, finish_reason: stop}],
}) + '\n\n';
const end = 'data: [DONE]\n\n';
const stream = text => new Response(text, {headers: {'content-type': 'text/event-stream'}});
const ok = () => stream(event('White ceramic mug. ') + event('Soft daylight.', 'stop') + end);
const calls = [];
function run(response, apiKey = key, subject = idea) {
  calls.length = 0;
  return writeBrief(subject, apiKey, async (input, init) => {
    calls.push(new Request(input, init));
    return response();
  });
}

test('two chunks, one Chat Completions request, no image request', async () => {
  assert.equal(await run(ok), 'White ceramic mug. Soft daylight.');
  assert.equal(calls.length, 1);
  const [request] = calls;
  assert.equal(request.url, 'https://api.darkapi.ai/v1/chat/completions');
  assert.equal(request.method, 'POST');
  assert.equal(request.redirect, 'error');
  assert.equal(request.headers.get('authorization'), 'Bearer ' + key);
  const body = await request.json();
  assert.equal(body.stream, true);
  assert.equal(body.model, 'deepseek/deepseek-v4.1-flash');
  assert.equal(body.max_tokens, 160);
  assert.equal(body.messages.at(-1).content, idea);
  assert.ok(!JSON.stringify(body).includes(key));
});

for (const status of [401, 402, 429, 503]) {
  test('HTTP '+status+' fails once without forwarding error details', async () => {
    await assert.rejects(run(() => Response.json({error: {message: key}}, {status})),
      {message: 'Brief unavailable. Check usage before trying again.'});
    assert.equal(calls.length, 1);
  });
}

for (const [label, body] of [
  ['empty', event('', 'stop') + end],
  ['truncated', event('Partial', 'length') + end],
  ['missing finish', event('Unfinished') + end],
  ['provider error', event('Partial') + 'data: {"error":{"message":"fixture-key"}}\n\n' + end],
]) {
  test('discard '+label+' output', async () => {
    await assert.rejects(run(() => stream(body)), {message: 'Brief unavailable. Check usage before trying again.'});
    assert.equal(calls.length, 1);
  });
}

test('missing key or subject is rejected locally', async () => {
  for (const [token, subject] of [['', idea], ['  ', idea], [key, '  ']]) {
    await assert.rejects(run(ok, token, subject), /subject and key/);
    assert.equal(calls.length, 0);
  }
});
