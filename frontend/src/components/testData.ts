import type { Provider, SystemStatus } from '../types/provider';

export const mockProviders: Provider[] = [
  {
    id: 'claude',
    displayName: 'CLAUDE',
    usagePercent: 45,
    limit: 1000,
    remaining: 550,
    resetTime: '2026-05-29T00:00:00Z',
    updatedAt: '2026-05-28T12:00:00Z',
    status: 'normal',
  },
  {
    id: 'codex',
    displayName: 'CODEX',
    usagePercent: 82,
    limit: 500,
    remaining: 90,
    resetTime: '2026-05-29T00:00:00Z',
    updatedAt: '2026-05-28T11:30:00Z',
    status: 'warning',
  },
  {
    id: 'gemini',
    displayName: 'GEMINI',
    usagePercent: 97,
    limit: 2000,
    remaining: 60,
    resetTime: null,
    updatedAt: '2026-05-28T10:00:00Z',
    status: 'critical',
  },
];

export const mockSystemStatus: SystemStatus = {
  providers: mockProviders,
  serverTime: '2026-05-28T13:00:00Z',
  connectionMode: 'wifi',
};
