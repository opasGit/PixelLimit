#pragma once

#include "provider_data.h"

namespace display_ui {

// Called once by main.cpp after LVGL is up. screenWidth/Height MUST match the
// current TFT rotation so layouts use the correct viewport.
void init(uint16_t screenWidth, uint16_t screenHeight);
void update(const SystemStatusData& status);

}  // namespace display_ui

// Defined in main.cpp. Persists the new rotation to NVS and reboots — LVGL's
// display driver isn't trivially resizable at runtime, so we restart instead.
void requestRotationToggle();
