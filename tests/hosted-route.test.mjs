import assert from 'node:assert/strict';
import { registerHooks } from 'node:module';
import { test } from 'node:test';

// Substitute only the Worker runtime bindings; import the real route below.
const workerModule = 'data:text/javascript,export%20const%20env%20%3D%20%7B%7D%3B';
registerHooks({
  resolve(specifier, context, nextResolve) {
    if (specifier === 'cloudflare:workers') {
      return { url: workerModule, shortCircuit: true };
    }
    return nextResolve(specifier, context);
  },
});
const { env } = await import(workerModule);
const { POST } = await import('../online/app/api/idea/route.ts');
const words = { words: ['rain', 'topology'], language: 'en' };

function request(body) {
  return new Request('https://idea-culture.invalid/api/idea', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

test('hosted API checks without a live provider', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => {
    throw new Error('Test did not configure a fake provider response');
  });
  await t.test('missing provider configuration returns 503 without a provider call', async () => {
    const response = await POST(request(words));
    assert.equal(response.status, 503);
    assert.equal(typeof (await response.json()).error, 'string');
    assert.equal(fetch.mock.callCount(), 0);
  });
  env.GEMINI_API_KEY = 'offline-test-key';
  await t.test('incomplete input returns 400 without a provider call', async () => {
    const response = await POST(request({ words: ['rain'] }));
    assert.equal(response.status, 400);
    assert.equal(fetch.mock.callCount(), 0);
  });
  await t.test('a valid provider result reaches the client', async () => {
    const expected = { name: 'Liquid Geometry', idea: 'Droplets redraw the boundaries of a space.' };
    fetch.mock.mockImplementationOnce(async () => Response.json({
      candidates: [{ content: { parts: [{ text: JSON.stringify(expected) }] } }],
    }));
    const response = await POST(request(words));
    assert.equal(response.status, 200);
    assert.deepEqual(await response.json(), expected);
    assert.equal(fetch.mock.callCount(), 1);
  });
  await t.test('provider unavailability returns 503 with an error message', async () => {
    fetch.mock.mockImplementationOnce(async () => new Response(null, { status: 503 }));
    const response = await POST(request(words));
    assert.equal(response.status, 503);
    assert.equal(typeof (await response.json()).error, 'string');
    assert.equal(fetch.mock.callCount(), 2);
  });
});
