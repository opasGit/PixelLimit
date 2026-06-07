import { describe, expect, test } from 'vitest';

import { getMood } from './mascot';

describe('getMood', () => {
  test.each([
    [92, 'happy'],
    [62, 'chill'],
    [38, 'tired'],
    [18, 'worried'],
    [5, 'dead'],
  ] as const)('maps %s percent remaining to %s', (percent, mood) => {
    expect(getMood(percent)).toBe(mood);
  });
});
