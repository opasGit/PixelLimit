#include "serial_parser.h"

#include <ArduinoJson.h>
#include <cstring>

#include "config.h"

namespace serial_parser {
namespace {

Stream* serialInput = &Serial;
char lineBuffer[SERIAL_LINE_MAX_LENGTH];
size_t lineLength = 0;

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

ProviderStatus parseStatus(const char* code) {
  if (strcmp(code, "N") == 0) {
    return ProviderStatus::Normal;
  }
  if (strcmp(code, "W") == 0) {
    return ProviderStatus::Warning;
  }
  if (strcmp(code, "C") == 0) {
    return ProviderStatus::Critical;
  }
  return ProviderStatus::Offline;
}

}  // namespace

void init(Stream& input) {
  serialInput = &input;
  lineLength = 0;
  memset(lineBuffer, 0, sizeof(lineBuffer));
}

bool readLine(SystemStatusData& status) {
  while (serialInput->available() > 0) {
    const char next = static_cast<char>(serialInput->read());

    if (next == '\r') {
      continue;
    }

    if (next == '\n') {
      lineBuffer[lineLength] = '\0';
      const bool parsed = parseLine(lineBuffer, status);
      lineLength = 0;
      lineBuffer[0] = '\0';
      return parsed;
    }

    if (lineLength < sizeof(lineBuffer) - 1) {
      lineBuffer[lineLength++] = next;
    } else {
      lineLength = 0;
      lineBuffer[0] = '\0';
      return false;
    }
  }

  return false;
}

bool parseLine(const char* line, SystemStatusData& status) {
  StaticJsonDocument<768> doc;
  const DeserializationError error = deserializeJson(doc, line);
  if (error) {
    return false;
  }

  JsonArray providers = doc["providers"].as<JsonArray>();
  if (providers.isNull()) {
    return false;
  }

  uint8_t index = 0;
  for (JsonObject provider : providers) {
    if (index >= 3) {
      break;
    }

    const char* id = provider["id"] | "";
    const char* statusCode = provider["st"] | "X";
    const ProviderId providerId = parseProviderId(id);

    ProviderData& slot = status.providers[index];
    slot = {
      providerId,
      displayNameFor(providerId),
      static_cast<uint8_t>(provider["pct"] | 0),
      0,
      static_cast<uint32_t>(provider["rem"] | 0),
      parseStatus(statusCode),
      static_cast<uint32_t>(provider["srst"] | 0),
      static_cast<uint8_t>(provider["wpct"] | 0xFF),
      static_cast<uint32_t>(provider["wrst"] | 0),
      static_cast<uint8_t>(provider["cpct"] | 0xFF),
      {0},
    };
    const char* mdl = provider["mdl"] | "";
    strncpy(slot.model, mdl, sizeof(slot.model) - 1);
    slot.model[sizeof(slot.model) - 1] = '\0';
    index++;
  }

  status.providerCount = index;
  status.updatedAtMs = millis();
  status.connected = index > 0;
  status.serverTimeUnix = static_cast<uint32_t>(doc["ts"] | 0UL);
  return status.connected;
}

}  // namespace serial_parser
