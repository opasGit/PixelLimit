#pragma once

#include <Arduino.h>

enum class ProviderId {
  Claude,
  Codex,
  Gemini
};

enum class ProviderStatus {
  Normal,
  Warning,
  Critical,
  Offline
};

struct ProviderData {
  ProviderId id;
  const char* displayName;
  uint8_t usagePercent;
  uint32_t limit;
  uint32_t remaining;
  ProviderStatus status;
};

struct SystemStatusData {
  ProviderData providers[3];
  uint8_t providerCount;
  unsigned long updatedAtMs;
  bool connected;
};

inline const char* providerIdToString(ProviderId id) {
  switch (id) {
    case ProviderId::Claude:
      return "claude";
    case ProviderId::Codex:
      return "codex";
    case ProviderId::Gemini:
      return "gemini";
  }
  return "unknown";
}

inline const char* statusToShortCode(ProviderStatus status) {
  switch (status) {
    case ProviderStatus::Normal:
      return "N";
    case ProviderStatus::Warning:
      return "W";
    case ProviderStatus::Critical:
      return "C";
    case ProviderStatus::Offline:
      return "X";
  }
  return "X";
}
