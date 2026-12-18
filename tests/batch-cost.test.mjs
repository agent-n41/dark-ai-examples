import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { runInNewContext } from 'node:vm';

const html = readFileSync(new URL('../batch-cost.html', import.meta.url), 'utf8');
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];

function calculator() {
  const elements = {};
  const defaults = { calls: 1000, input: 10000, outA: 2000, outB: 5000 };
  const get = id => elements[id] ??= {
    defaultValue: defaults[id], style: {}, values: [],
    add(option) { this.values.push(option.value); },
    addEventListener(event, callback) { this[event] = callback; },
    get valueAsNumber() { return Number(this.value); },
    get selectedIndex() { return this.values.indexOf(this.value); },
  };
  runInNewContext(code, {
    document: { getElementById: get, querySelectorAll: () => Object.keys(defaults).map(get) },
    Option: function Option(name, value) { this.value = value; },
  }, { timeout: 1000 });
  return elements;
}

test('rounds each request before computing totals and the difference', () => {
  const ui = calculator();
  assert.equal(ui.totalA.textContent, '$2.16');
  ui.input.value = 1;
  ui.calls.value = 10;
  ui.outA.value = 0;
  ui.outB.value = 1;
  ui.input.input();
  assert.equal(ui.totalA.textContent, '$0.00001');
  assert.equal(ui.totalB.textContent, '$0.00001');
  assert.match(ui.difference.textContent, /same/);
});

test('applies the long-input rate to both sides of each request and respects limits', () => {
  const ui = calculator();
  ui.calls.value = 1;
  ui.outA.value = 1000;
  ui.outB.value = 0;
  for (const [model, limit, ordinary, long] of [
    ['google/gemini-4-neon', 200000, '$0.2448', '$0.487202'],
    ['anthropic/claude-haiku-5.5', 200000, '$0.05125', '$0.101876'],
    ['openai/gpt-6-astra', 272000, '$0.6624', '$1.320005'],
  ]) {
    ui.model.value = model;
    ui.input.value = limit;
    ui.model.change();
    assert.equal(ui.totalA.textContent, ordinary);
    ui.input.value = limit + 1;
    ui.input.input();
    assert.equal(ui.totalA.textContent, long);
    assert.match(ui.rates.textContent, /Long-context/);
  }
  ui.outA.value = 32769;
  ui.outA.input();
  assert.equal(ui.result.hidden, true);
  ui.reset.click();
  assert.equal(ui.result.hidden, false);
  assert.equal(ui.totalA.textContent, '$2.16');
});
