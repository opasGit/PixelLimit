#include <Arduino.h>
#include <TFT_eSPI.h>
#include <lvgl.h>

#include "config.h"
#include "display_ui.h"
#include "provider_data.h"
#include "serial_parser.h"
#include "wifi_client.h"

namespace {

SystemStatusData currentStatus = {
  {},
  0,
  0,
  false,
};

TFT_eSPI tft;
lv_disp_draw_buf_t drawBuffer;
lv_color_t lvBuffer[320 * 12];

void enableBacklight() {
#if defined(TFT_BL)
  Serial.print("TFT_BL=");
  Serial.print(TFT_BL);
  Serial.print(" backlight_on=");
  Serial.println(TFT_BACKLIGHT_ON);
  pinMode(TFT_BL, OUTPUT);
  digitalWrite(TFT_BL, !TFT_BACKLIGHT_ON);
  delay(200);
  digitalWrite(TFT_BL, TFT_BACKLIGHT_ON);
  delay(200);
  digitalWrite(TFT_BL, !TFT_BACKLIGHT_ON);
  delay(200);
  digitalWrite(TFT_BL, TFT_BACKLIGHT_ON);
#endif

  const uint8_t fallbackBacklightPins[] = {21, 27, 32, 33, 4};
  Serial.print("Backlight probe pins:");
  for (uint8_t index = 0; index < sizeof(fallbackBacklightPins); index++) {
    const uint8_t pin = fallbackBacklightPins[index];
    Serial.print(" ");
    Serial.print(pin);
    pinMode(pin, OUTPUT);
    digitalWrite(pin, HIGH);
  }
  Serial.println();
}

void showBootTestPattern() {
  Serial.println("TFT boot test pattern");
  tft.fillScreen(TFT_BLACK);
  tft.fillRect(0, 0, 107, 240, TFT_RED);
  tft.fillRect(107, 0, 106, 240, TFT_GREEN);
  tft.fillRect(213, 0, 107, 240, TFT_BLUE);
  tft.setTextColor(TFT_WHITE, TFT_BLACK);
  tft.setTextDatum(MC_DATUM);
  tft.drawString("PixelLimit", 160, 112, 4);
  delay(900);
}

void flushDisplay(lv_disp_drv_t* display, const lv_area_t* area, lv_color_t* colorPointer) {
  const uint32_t width = area->x2 - area->x1 + 1;
  const uint32_t height = area->y2 - area->y1 + 1;

  tft.startWrite();
  tft.setAddrWindow(area->x1, area->y1, width, height);
  tft.pushColors(reinterpret_cast<uint16_t*>(colorPointer), width * height, true);
  tft.endWrite();

  lv_disp_flush_ready(display);
}

void initDisplay() {
  enableBacklight();
  Serial.print("TFT pins MISO=");
  Serial.print(TFT_MISO);
  Serial.print(" MOSI=");
  Serial.print(TFT_MOSI);
  Serial.print(" SCLK=");
  Serial.print(TFT_SCLK);
  Serial.print(" CS=");
  Serial.print(TFT_CS);
  Serial.print(" DC=");
  Serial.print(TFT_DC);
  Serial.print(" RST=");
  Serial.println(TFT_RST);
  tft.begin();
  tft.setRotation(1);
  showBootTestPattern();

  lv_init();
  lv_disp_draw_buf_init(&drawBuffer, lvBuffer, nullptr, 320 * 12);

  static lv_disp_drv_t displayDriver;
  lv_disp_drv_init(&displayDriver);
  displayDriver.hor_res = 320;
  displayDriver.ver_res = 240;
  displayDriver.flush_cb = flushDisplay;
  displayDriver.draw_buf = &drawBuffer;
  lv_disp_drv_register(&displayDriver);

  display_ui::init();
}

void renderStatusToSerial(const SystemStatusData& status) {
  Serial.print("PixelLimit providers: ");
  Serial.println(status.providerCount);

  for (uint8_t index = 0; index < status.providerCount; index++) {
    const ProviderData& provider = status.providers[index];
    Serial.print(provider.displayName);
    Serial.print(" ");
    Serial.print(provider.usagePercent);
    Serial.print("% ");
    Serial.print(provider.remaining);
    Serial.print(" remaining ");
    Serial.println(statusToShortCode(provider.status));
  }
}

}  // namespace

void setup() {
  Serial.begin(SERIAL_BAUD_RATE);
  delay(100);
  initDisplay();

#if CONNECTION_MODE == CONNECTION_MODE_SERIAL
  serial_parser::init(Serial);
  Serial.println("PixelLimit serial mode ready");
#else
  wifi_client::connect();
  Serial.println("PixelLimit Wi-Fi mode ready");
#endif
}

void loop() {
#if CONNECTION_MODE == CONNECTION_MODE_SERIAL
  if (serial_parser::readLine(currentStatus)) {
    display_ui::update(currentStatus);
    renderStatusToSerial(currentStatus);
  }
#else
  if (wifi_client::fetchIfDue(currentStatus)) {
    display_ui::update(currentStatus);
    renderStatusToSerial(currentStatus);
  }
#endif
  lv_tick_inc(5);
  lv_timer_handler();
  delay(5);
}
