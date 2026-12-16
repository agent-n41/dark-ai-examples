import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { runInNewContext } from 'node:vm';

const flow = JSON.parse(readFileSync(new URL('../n8n/check-model.json', import.meta.url), 'utf8'));
const [start, requirements, request, check] = flow.nodes.filter(n => n.type !== 'n8n-nodes-base.stickyNote');
const defaults = Object.fromEntries(requirements.parameters.assignments.assignments.map(a => [a.name, a.value]));
const first = {
  id: defaults.modelId, category: 'text', isEnabled: true,
  supportsVision: false, supportsTools: true, supportsStreaming: true,
  contextWindow: 8192, gatewayMaxOutputTokens: 2048,
};
const second = { ...first, id: defaults.alternativeId, supportsVision: true };

function run(models = [first, second], changes = {}, count = 1) {
  const values = { ...defaults, ...changes };
  const output = runInNewContext('(function () {\n' + check.parameters.jsCode + '\n})()', {
    $input: { all: () => Array(count).fill({ json: { models } }) },
    $: name => {
      assert.equal(name, requirements.name);
      return { all: () => [{ json: values }] };
    },
  }, { timeout: 1000 });
  assert.equal(output.length, 1);
  const result = output[0].json;
  if (result.decision !== 'ready') {
    assert.equal(result.decision, 'review');
    assert.equal(result.modelId, null);
  } else {
    assert.equal(result.modelId, values.modelId);
  }
  return result;
}

test('manual workflow has one fixed public GET and no credentials', () => {
  assert.equal(flow.active, false);
  assert.deepEqual(flow.pinData, {});
  assert.deepEqual([start, requirements, request, check].map(n => n.type),
    ['manualTrigger', 'set', 'httpRequest', 'code'].map(s => 'n8n-nodes-base.' + s));
  assert.deepEqual(request.parameters, {
    method: 'GET', url: 'https://darkapi.ai/api/v1/models',
    options: { timeout: 15000, response: { response: { responseFormat: 'json' } },
      redirect: { redirect: { followRedirects: false } } },
  });
  for (const n of flow.nodes) {
    for (const key of ['credentials', 'continueOnFail', 'onError', 'disabled']) assert.ok(!(key in n));
  }
  assert.doesNotMatch(check.parameters.jsCode, /https?:|require\(|\$env|fetch\(|process\.|eval\(/);
  assert.deepEqual(Object.keys(flow.connections), [start.name, requirements.name, request.name]);
  for (const [from, to] of [[start, requirements], [requirements, request], [request, check]]) {
    assert.deepEqual(flow.connections[from.name], { main: [[{ node: to.name, type: 'main', index: 0 }]] });
  }
});
test('a candidate for images must be reviewed before changing models', () => {
  const result = run();
  assert.equal(result.decision, 'review');
  assert.match(result.reason, /vision/i);
  assert.equal(result.suggestion, second.id);
  assert.equal(run([second], { modelId: second.id, alternativeId: '' }).decision, 'ready');
});
test('a text job can use its first choice without automatic substitution', () => {
  const result = run([first], { needsVision: false, alternativeId: '' });
  assert.equal(result.decision, 'ready');
  assert.equal(result.suggestion, null);
});
test('enabled text, tools, streaming and exact IDs must match', () => {
  for (const patch of [{ isEnabled: false }, { isEnabled: 1 }, { id: first.id + 'x' },
    { category: 'image' }, { supportsVision: 'true' }, { supportsTools: false }, { supportsStreaming: null }]) {
    const result = run([{ ...second, id: first.id, ...patch }]);
    assert.equal(result.decision, 'review');
    assert.equal(result.suggestion, null);
  }
});
test('bad catalog rows and duplicates cannot approve a model', () => {
  for (const models of [null, {}, [], [null], [first, first], [{ ...first, contextWindow: 0 }],
    [{ ...first, gatewayMaxOutputTokens: undefined }], [{ ...first, contextWindow: '8192' }]]) {
    assert.equal(run(models, { needsVision: false }).decision, 'review');
  }
  for (const count of [0, 2]) assert.equal(run([first], { needsVision: false }, count).decision, 'review');
  assert.equal(run([first, second, second]).suggestion, null);
});
test('token counts must fit both the context window and the output cap', () => {
  const exact = { needsVision: false, inputTokens: 6144, maxOutputTokens: 2048 };
  assert.equal(run([first], exact).decision, 'ready');
  for (const patch of [{ inputTokens: 6145 }, { inputTokens: 1, maxOutputTokens: 2049 }]) {
    assert.equal(run([first], { ...exact, ...patch }).decision, 'review');
  }
});
test('invalid inputs never approve a model', () => {
  for (const patch of [{ needsVision: 'false' }, { needsTools: 0 }, { needsStreaming: undefined },
    { modelId: '' }, { modelId: '  ' }, { inputTokens: 1.5 }, { inputTokens: '100' },
    { inputTokens: Number.MAX_SAFE_INTEGER }, { maxOutputTokens: -1 }, { maxOutputTokens: 0 }]) {
    const result = run([first, second], { needsVision: false, ...patch });
    assert.equal(result.decision, 'review');
    assert.equal(result.suggestion, null);
  }
});
