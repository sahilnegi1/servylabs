import test from 'node:test';
import assert from 'node:assert/strict';
import { clockReading, nextChoice, preferredTopic, composeEmail, copyDraft } from '../dist/logic.js';

test('India midnight rolls over from the previous UTC date', () => {
  assert.deepEqual(clockReading(Date.parse('2026-12-31T18:30:00Z')),
    { angles: [0, 0, 0], label: '00:00 IST' });
});
test('noon points both hands at twelve', () => {
  assert.deepEqual(clockReading(Date.parse('2026-12-24T06:30:00Z')),
    { angles: [0, 0, 0], label: '12:00 IST' });
});
test('each hand includes fractional time from the same timestamp', () => {
  assert.deepEqual(clockReading(Date.parse('2026-05-13T03:00:30.999Z')),
    { angles: [255.25, 183, 180], label: '08:30 IST' });
});
test('keyboard controls wrap within each selector', () => {
  assert.equal(nextChoice('ArrowRight', 2, 3), 0);
  assert.equal(nextChoice('ArrowLeft', 0, 4), 3);
  assert.equal(nextChoice('Home', 2, 3), 0);
  assert.equal(nextChoice('End', 0, 4), 3);
  assert.equal(nextChoice('ArrowLeft', 0, 1), 0);
});
test('unhandled keys and empty selectors are ignored', () => {
  for (const key of ['Tab', 'Enter', 'constructor', 'Escape', 'ArrowUp'])
    assert.equal(nextChoice(key, 2, 4), null);
  assert.equal(nextChoice('Home', 0, 0), null);
});
const drafts = new Map([['smart-brief', 'sample'], ['itsm', 'incident'], ['project', 'custom']]);
test('topic links accept names from the menu only', () => {
  assert.equal(preferredTopic('?a=1&topic=smart%2Dbrief', drafts, 'project'), 'smart-brief');
  assert.equal(preferredTopic('?topic=itsm', drafts, 'project'), 'itsm');
  for (const query of ['', '?topic=', '?topic=__proto__', '?topic=<script>', '?topic=bogus'])
    assert.equal(preferredTopic(query, drafts, 'project'), 'project');
});
test('email drafts preserve symbols and line breaks without changing recipients', () => {
  const uri = new URL(composeEmail('team@example.org', 'AI & IT', 'A + B\n#one?&bcc=blocked@example.org'));
  assert.equal(uri.pathname, 'team@example.org');
  assert.equal(uri.searchParams.get('subject'), 'Servieon Labs | AI & IT');
  assert.equal(uri.searchParams.get('body'), 'A + B\n#one?&bcc=blocked@example.org');
  assert.equal(uri.searchParams.size, 2);
});
test('supported clipboard writes once without fallback', async () => {
  const calls = [];
  assert.equal(await copyDraft('draft', v => calls.push(v), () => calls.push('fallback')), true);
  assert.deepEqual(calls, ['draft']);
});
test('an unavailable clipboard falls back to selection', async () => {
  let tried = false;
  const denied = () => Promise.reject(new Error('permission denied'));
  assert.equal(await copyDraft('draft', denied, () => { tried = true; return true; }), true);
  assert.ok(tried);
  assert.equal(await copyDraft('draft', denied, () => false), false);
  assert.equal(await copyDraft('draft', denied, () => {throw new Error('unavailable');}), false);
});
test('blank drafts do not modify the clipboard', async () => {
  let calls = 0;
  assert.equal(await copyDraft(' \n ', () => ++calls, () => ++calls), false);
  assert.equal(calls, 0);
});
