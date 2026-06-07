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
  // Optional extras — populated when the sender includes them (poll_loop does this
  // for Claude). All zero / 0xFF / empty means "not provided".
  uint32_t sessionResetUnix;  // 0 = unknown
  uint8_t weeklyPercent;      // 0xFF = unknown
  uint32_t weeklyResetUnix;   // 0 = unknown
  uint8_t contextPercent;     // 0xFF = unknown — context window % (input+cache / model ctx window)
  char model[28];             // empty = unknown — actual model in use from poll_loop
};

struct SystemStatusData {
  ProviderData providers[3];
  uint8_t providerCount;
  unsigned long updatedAtMs;
  bool connected;
  uint32_t serverTimeUnix;  // wall-clock seconds from the sender's `ts` field (0 if unknown)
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
