import type { ProviderId } from '../types/provider';
import type { Provider } from '../types/provider';

export interface ProviderMeta {
  key: ProviderId;
  name: string;
  color: string;
  colorDark: string;
  colorLight: string;
}

export const PROVIDER_META: Record<ProviderId, ProviderMeta> = {
  claude: { key: 'claude', name: 'CLAUDE', color: '#D97757', colorDark: '#8B4A36', colorLight: '#F4B89E' },
  codex:  { key: 'codex',  name: 'CODEX',  color: '#10A37F', colorDark: '#0A6B53', colorLight: '#4FD9B0' },
  gemini: { key: 'gemini', name: 'GEMINI', color: '#4285F4', colorDark: '#1A5BC4', colorLight: '#8AB4F8' },
};

export const PROVIDERS: ProviderMeta[] = [
  PROVIDER_META.claude,
  PROVIDER_META.codex,
  PROVIDER_META.gemini,
];

export function remainingPercentForProvider(provider: Pick<Provider, 'id' | 'usagePercent'>): number {
  return provider.id === 'codex' ? provider.usagePercent : 100 - provider.usagePercent;
}

export function riskPercentForProvider(provider: Pick<Provider, 'id' | 'usagePercent'>): number {
  return 100 - remainingPercentForProvider(provider);
}
