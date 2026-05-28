export type ProviderId = 'claude' | 'codex' | 'gemini';

export type ProviderStatus = 'normal' | 'warning' | 'critical' | 'offline';

export type ConnectionMode = 'wifi' | 'serial';

export interface Provider {
  id: ProviderId;
  displayName: 'CLAUDE' | 'CODEX' | 'GEMINI';
  usagePercent: number;
  limit: number;
  remaining: number;
  resetTime: string | null;
  updatedAt: string;
  status: ProviderStatus;
}

export interface SystemStatus {
  providers: Provider[];
  serverTime: string;
  connectionMode: ConnectionMode;
}

export interface ProviderUpdateRequest {
  usagePercent?: number;
  limit?: number;
  remaining?: number;
  resetTime?: string | null;
}

export interface SerialMessage {
  providers: SerialProvider[];
  ts: number;
}

export interface SerialProvider {
  id: ProviderId;
  pct: number;
  rem: number;
  st: 'N' | 'W' | 'C' | 'X';
}
