#include "wifi_client.h"

#include <Arduino.h>
#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <WiFi.h>
#include <cstring>

#include "config.h"

namespace wifi_client {
namespace {

unsigned long lastFetchMs = 0;

ProviderId parseProviderId(const char* id) {
  if (strcmp(id, "claude") == 0) {
    return ProviderId::Claude;
  }
  if (strcmp(id, "codex") == 0) {
    return ProviderId::Codex;
  }
  return ProviderId::Gemini;
}

const char* displayNameFor(ProviderId id) {
  switch (id) {
    case ProviderId::Claude:
      return "CLAUDE";
    case ProviderId::Codex:
      return "CODEX";
    case ProviderId::Gemini:
      return "GEMINI";
  }
  return "UNKNOWN";
}

ProviderStatus parseStatus(const char* status) {
  if (strcmp(status, "normal") == 0) {
    return ProviderStatus::Normal;
  }
  if (strcmp(status, "warning") == 0) {
    return ProviderStatus::Warning;
  }
  if (strcmp(status, "critical") == 0) {
    return ProviderStatus::Critical;
  }
  return ProviderStatus::Offline;
}

String statusUrl() {
  String url = "http://";
  url += API_HOST;
  url += ":";
  url += API_PORT;
  url += API_STATUS_PATH;
  return url;
}

}  // namespace

void connect() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  const unsigned long startMs = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - startMs < 15000) {
    delay(250);
  }
}

bool fetchIfDue(SystemStatusData& status) {
  const unsigned long now = millis();
  if (lastFetchMs != 0 && now - lastFetchMs < API_POLL_INTERVAL_MS) {
    return false;
  }

  lastFetchMs = now;
  return fetchNow(status);
}

bool fetchNow(SystemStatusData& status) {
  if (WiFi.status() != WL_CONNECTED) {
    status.connected = false;
    return false;
  }

  HTTPClient http;
  http.begin(statusUrl());
  const int responseCode = http.GET();
  if (responseCode != 200) {
    http.end();
    status.connected = false;
    return false;
  }

  const String payload = http.getString();
  http.end();
  return parseResponse(payload.c_str(), status);
}

bool parseResponse(const char* payload, SystemStatusData& status) {
  StaticJsonDocument<1536> doc;
  const DeserializationError error = deserializeJson(doc, payload);
  if (error) {
    status.connected = false;
    return false;
  }

  JsonArray providers = doc["providers"].as<JsonArray>();
  if (providers.isNull()) {
    status.connected = false;
    return false;
  }

  uint8_t index = 0;
  for (JsonObject provider : providers) {
    if (index >= 3) {
      break;
    }

    const char* id = provider["id"] | "";
    const char* statusText = provider["status"] | "offline";
    const ProviderId providerId = parseProviderId(id);

    status.providers[index] = {
      providerId,
      displayNameFor(providerId),
      static_cast<uint8_t>(provider["usagePercent"] | 0),
      static_cast<uint32_t>(provider["limit"] | 0),
      static_cast<uint32_t>(provider["remaining"] | 0),
      parseStatus(statusText),
      0,      // sessionResetUnix — not yet exposed via /status
      0xFF,   // weeklyPercent — unknown
      0,      // weeklyResetUnix — unknown
      0xFF,   // contextPercent — unknown
      {0},    // model — not yet exposed via /status
    };
    index++;
  }

  status.providerCount = index;
  status.updatedAtMs = millis();
  status.connected = index > 0;
  status.serverTimeUnix = 0;  // /status endpoint doesn't currently include a timestamp
  return status.connected;
}

}  // namespace wifi_client
