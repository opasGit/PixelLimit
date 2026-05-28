#pragma once

#include <Arduino.h>

#include "provider_data.h"

namespace serial_parser {

void init(Stream& input = Serial);
bool readLine(SystemStatusData& status);
bool parseLine(const char* line, SystemStatusData& status);

}  // namespace serial_parser
