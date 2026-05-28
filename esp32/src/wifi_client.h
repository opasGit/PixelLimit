#pragma once

#include "provider_data.h"

namespace wifi_client {

void connect();
bool fetchIfDue(SystemStatusData& status);
bool fetchNow(SystemStatusData& status);
bool parseResponse(const char* payload, SystemStatusData& status);

}  // namespace wifi_client
