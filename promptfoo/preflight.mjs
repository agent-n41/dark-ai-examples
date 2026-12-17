/** Exercise the installed Promptfoo CLI against a local gateway and two synthetic cases. */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const cli = fileURLToPath(new URL('./node_modules/promptfoo/dist/src/entrypoint.js', import.meta.url));
const config = JSON.parse(readFileSync(new URL('./darkapi-eval.json', import.meta.url)));
assert.equal(config.providers.length, 1);
const [provider] = config.providers;
assert.equal(provider.config.apiBaseUrl, 'https://api.darkapi.ai/v1');
assert.ok(config.tests.every(t => t.assert.every(a => a.type === 'equals')));

const key = 'fixture-' + randomUUID();
const other = 'unused-' + randomUUID();
const calls = [];
let wrong = false;
const gateway = createServer(async (req, res) => {
  let body = '';
  for await (const chunk of req) body += chunk;
  const { model, messages, max_tokens } = JSON.parse(body);
  const prompt = messages.at(-1).content;
  const label = prompt.includes('charged twice') ? 'billing' :
    prompt.includes('reset link') ? 'access' : 'unknown';
  calls.push({ method: req.method, path: req.url, model, label, max_tokens,
    correctKey: req.headers.authorization === 'Bearer ' + key,
    cleanBody: !body.includes(key) && !body.includes(other) });
  res.writeHead(200, { 'content-type': 'application/json' });
  res.end(JSON.stringify({ id: 'chatcmpl-demo', object: 'chat.completion', model,
    created: 1750000000, choices: [{ index: 0, finish_reason: 'stop',
      message: { role: 'assistant', content: wrong ? 'billing' : label } }],
    usage: { prompt_tokens: 31, completion_tokens: 2, total_tokens: 33 } }));
});
// Drop proxy tunnels locally, including Promptfoo's telemetry opt-out acknowledgment.
gateway.on('connect', (_, socket) => socket.destroy());
gateway.listen(0, '127.0.0.1');
await once(gateway, 'listening');
const root = 'http://127.0.0.1:' + gateway.address().port;
provider.config.apiBaseUrl = root + '/v1';

async function run(scenario) {
  wrong = scenario === 'negative';
  const noKey = scenario === 'missing-key';
  calls.length = 0;
  const dir = mkdtempSync(join(tmpdir(), 'darkapi-eval-'));
  try {
    writeFileSync(join(dir, 'config.json'), JSON.stringify(config));
    const child = spawn(process.execPath, [cli, 'eval', '-c', 'config.json',
      '--no-cache', '--no-share', '--no-write', '--max-concurrency', '1',
      '-o', 'result.json'], {
      cwd: dir, timeout: 45000, env: {
        HOME: dir, TMPDIR: dir, PROMPTFOO_CONFIG_DIR: dir, CI: 'true',
        PROMPTFOO_DISABLE_TELEMETRY: '1', PROMPTFOO_DISABLE_UPDATE: '1',
        PROMPTFOO_DISABLE_SHARING: '1', PROMPTFOO_INSECURE_SSL: 'false',
        HTTP_PROXY: root, HTTPS_PROXY: root, NO_PROXY: '127.0.0.1',
        OPENAI_API_KEY: other, ...(noKey ? {} : { DARKAPI_KEY: key }),
      }, stdio: ['ignore', 'pipe', 'pipe'],
    });
    let output = '';
    child.stdout.on('data', data => { output += data; });
    child.stderr.on('data', data => { output += data; });
    const [exit] = await once(child, 'close');
    if (noKey) {
      assert.equal(exit, 1, 'Credential check must fail');
      assert.match(output, /DARKAPI_KEY/);
      assert.deepEqual(calls, [], 'Missing DARKAPI_KEY must block all model calls');
      return;
    }
    assert.equal(exit, wrong ? 100 : 0, output.replaceAll(key, '***').replaceAll(other, '***'));
    assert.deepEqual(calls, ['billing', 'access'].map(label => ({
      method: 'POST', path: '/v1/chat/completions', model: 'deepseek/deepseek-v4.1-flash',
      max_tokens: 128, label, correctKey: true, cleanBody: true,
    })));
    const { results: { stats } } = JSON.parse(readFileSync(join(dir, 'result.json')));
    assert.deepEqual([stats.successes, stats.failures, stats.errors],
      wrong ? [1, 1, 0] : [2, 0, 0]);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}
try {
  await run('positive');
  console.log('PASS two chat requests, dedicated key, expected model, two matches');
  await run('negative');
  console.log('PASS a wrong label fails the evaluation with no extra model calls');
  await run('missing-key');
  console.log('PASS missing DARKAPI_KEY stops before any model request');
} finally {
  gateway.close();
  gateway.closeAllConnections();
}
