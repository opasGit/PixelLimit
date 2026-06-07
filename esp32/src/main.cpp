#include <Arduino.h>
#include <Preferences.h>
#include <SPI.h>
#include <TFT_eSPI.h>
#include <XPT2046_Touchscreen.h>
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
  0,
};

TFT_eSPI tft;
lv_disp_draw_buf_t drawBuffer;
lv_color_t lvBuffer[320 * 12];

// CYD rev1: XPT2046 touch is on a SEPARATE HSPI bus, NOT shared with the TFT (VSPI).
SPIClass touchSpi(HSPI);
XPT2046_Touchscreen touch(XPT2046_CS, XPT2046_IRQ);

// Rotation is fixed to landscape (1). The portrait path turned out unreliable on this
// CYD revision — the touch panel mapping needs per-unit work — so we lock it for now.
constexpr uint8_t currentRotation = 1;

// Per-rotation calibration. The CYD touch panel is physically fixed under the LCD;
// when the display rotates, the same raw value lands at a different screen coordinate.
// Rather than guess the swap/flip, the wizard captures four crosshair taps in the
// CURRENT screen orientation and we derive the full transform directly from those.
//
// swapAxes=true means raw-X moves vertically on screen and raw-Y moves horizontally.
// srcXMin/srcXMax are the source-axis raw bounds mapping to screen X 0..W-1
// (and may be inverted — map() handles that).
struct TouchCal {
  bool swapAxes;
  uint16_t srcXMin;
  uint16_t srcXMax;
  uint16_t srcYMin;
  uint16_t srcYMax;
};

// Sensible defaults for CYD rev1 landscape (rotation=1) so out-of-the-box taps roughly land.
static TouchCal touchCal = {false, 200, 3900, 240, 3800};

static const char* calKeyForRotation(uint8_t rot) {
  return rot == 0 ? "tcal5_0" : "tcal5_1";
}

static void saveCalibration(const TouchCal& cal, uint8_t rot) {
  Preferences prefs;
  prefs.begin("pixelimit", false);
  prefs.putBytes(calKeyForRotation(rot), &cal, sizeof(TouchCal));
  prefs.end();
}

static bool loadCalibration(TouchCal& cal, uint8_t rot) {
  Preferences prefs;
  prefs.begin("pixelimit", true);
  const size_t len = prefs.getBytes(calKeyForRotation(rot), &cal, sizeof(TouchCal));
  prefs.end();
  return len == sizeof(TouchCal);
}

// Sample raw XPT2046 with light averaging, only if a touch is actually present.
static bool sampleRaw(uint16_t& rx, uint16_t& ry) {
  if (!touch.tirqTouched() || !touch.touched()) return false;
  TS_Point p = touch.getPoint();
  if (p.z < 200) return false;
  rx = p.x;
  ry = p.y;
  return true;
}

// Map raw XPT2046 into screen coords using the active calibration. swapAxes flips
// which raw axis drives which screen axis; map() handles inverted ranges fine.
static void mapToScreen(uint16_t rx, uint16_t ry, int16_t& sx, int16_t& sy) {
  const uint16_t screenW = (currentRotation == 0) ? 240 : 320;
  const uint16_t screenH = (currentRotation == 0) ? 320 : 240;
  const long sourceX = touchCal.swapAxes ? static_cast<long>(ry) : static_cast<long>(rx);
  const long sourceY = touchCal.swapAxes ? static_cast<long>(rx) : static_cast<long>(ry);
  const long mx = map(sourceX, touchCal.srcXMin, touchCal.srcXMax, 0, screenW - 1);
  const long my = map(sourceY, touchCal.srcYMin, touchCal.srcYMax, 0, screenH - 1);
  sx = constrain(static_cast<int16_t>(mx), 0, static_cast<int16_t>(screenW - 1));
  sy = constrain(static_cast<int16_t>(my), 0, static_cast<int16_t>(screenH - 1));
}

static bool waitForTouchSample(uint16_t& rx, uint16_t& ry, uint32_t timeoutMs) {
  const uint32_t start = millis();
  while (millis() - start < timeoutMs) {
    if (sampleRaw(rx, ry)) {
      // small settle / debounce, then re-sample to avoid jitter from press transient
      delay(60);
      if (sampleRaw(rx, ry)) {
        // wait for release
        while (touch.touched()) delay(10);
        return true;
      }
    }
    delay(10);
  }
  return false;
}

static void drawCrosshair(int16_t cx, int16_t cy) {
  tft.fillScreen(TFT_BLACK);
  tft.setTextColor(TFT_WHITE, TFT_BLACK);
  tft.setTextDatum(MC_DATUM);
  tft.drawString("TAP CROSSHAIR", 160, 130, 2);
  tft.drawLine(cx - 12, cy, cx + 12, cy, TFT_WHITE);
  tft.drawLine(cx, cy - 12, cx, cy + 12, TFT_WHITE);
  tft.drawCircle(cx, cy, 6, TFT_YELLOW);
}

static void runTouchCalibrationWizard() {
  Serial.println("Touch calibration wizard");
  const uint16_t screenW = (currentRotation == 0) ? 240 : 320;
  const uint16_t screenH = (currentRotation == 0) ? 320 : 240;
  // Crosshair targets in current screen coords: TL, TR, BL, BR.
  const int16_t inset = 20;
  const int16_t targets[4][2] = {
    {inset,                  inset},
    {static_cast<int16_t>(screenW - 1 - inset), inset},
    {inset,                  static_cast<int16_t>(screenH - 1 - inset)},
    {static_cast<int16_t>(screenW - 1 - inset), static_cast<int16_t>(screenH - 1 - inset)},
  };
  uint16_t rxArr[4] = {0}, ryArr[4] = {0};

  for (uint8_t i = 0; i < 4; i++) {
    drawCrosshair(targets[i][0], targets[i][1]);
    uint16_t rx = 0, ry = 0;
    if (!waitForTouchSample(rx, ry, 15000)) {
      Serial.println("Calibration timeout — keeping previous values");
      return;
    }
    rxArr[i] = rx;
    ryArr[i] = ry;
    Serial.print("cal pt "); Serial.print(i); Serial.print(" target=(");
    Serial.print(targets[i][0]); Serial.print(','); Serial.print(targets[i][1]);
    Serial.print(") raw=("); Serial.print(rx); Serial.print(','); Serial.print(ry); Serial.println(')');
    delay(250);
  }

  // Decide whether raw-X drives screen-X or screen-Y. The crosshairs at the same screen-Y
  // (TL vs TR) differ only horizontally — whichever raw axis changes more between them
  // is the one driving screen-X.
  const long dRX_horizontal = abs(static_cast<long>(rxArr[1]) - static_cast<long>(rxArr[0]));
  const long dRY_horizontal = abs(static_cast<long>(ryArr[1]) - static_cast<long>(ryArr[0]));
  touchCal.swapAxes = (dRY_horizontal > dRX_horizontal);
  Serial.print("swapAxes="); Serial.println(touchCal.swapAxes ? "true" : "false");

  // Pick the source raw axis for each screen axis, then take the average raw value at
  // each end of that axis. Keep them ordered as captured (no min/max sort) — map() copes
  // with descending ranges, and preserving order lets us detect inverted panels.
  const uint16_t srcXFor0 = touchCal.swapAxes
      ? (ryArr[0] + ryArr[2]) / 2  // TL + BL (screen-X = left)
      : (rxArr[0] + rxArr[2]) / 2;
  const uint16_t srcXFor1 = touchCal.swapAxes
      ? (ryArr[1] + ryArr[3]) / 2  // TR + BR (screen-X = right)
      : (rxArr[1] + rxArr[3]) / 2;
  const uint16_t srcYFor0 = touchCal.swapAxes
      ? (rxArr[0] + rxArr[1]) / 2  // TL + TR (screen-Y = top)
      : (ryArr[0] + ryArr[1]) / 2;
  const uint16_t srcYFor1 = touchCal.swapAxes
      ? (rxArr[2] + rxArr[3]) / 2  // BL + BR (screen-Y = bottom)
      : (ryArr[2] + ryArr[3]) / 2;

  // The calibration maps source-raw → screen 0..W-1. Inset of 20 means our captured
  // raw values correspond to screen 20 and screen (W-1-20), so we extrapolate to 0..W-1.
  auto extrapolate = [](uint16_t rawAt20, uint16_t rawAtFar, int16_t farPos) {
    const long span = static_cast<long>(rawAtFar) - static_cast<long>(rawAt20);
    const long stepPerPixel = span / (farPos - 20);
    return TouchCal{false, static_cast<uint16_t>(rawAt20 - stepPerPixel * 20),
                    static_cast<uint16_t>(rawAt20 + stepPerPixel * (farPos - 20 + 20)), 0, 0};
  };
  (void)extrapolate;  // suppress unused warning if we choose not to extrapolate below

  // Direct: assume the captured raw bounds approximately are 0..W-1 already. Small inset
  // tolerance is acceptable for tap-sized targets.
  touchCal.srcXMin = srcXFor0;
  touchCal.srcXMax = srcXFor1;
  touchCal.srcYMin = srcYFor0;
  touchCal.srcYMax = srcYFor1;

  saveCalibration(touchCal, currentRotation);

  Serial.print("Calibration saved rot="); Serial.print(currentRotation);
  Serial.print(" swap="); Serial.print(touchCal.swapAxes ? 1 : 0);
  Serial.print(" srcX=["); Serial.print(touchCal.srcXMin); Serial.print(',');
  Serial.print(touchCal.srcXMax); Serial.print("] srcY=[");
  Serial.print(touchCal.srcYMin); Serial.print(',');
  Serial.print(touchCal.srcYMax); Serial.println(']');

  tft.fillScreen(TFT_BLACK);
  tft.setTextColor(TFT_WHITE, TFT_BLACK);
  tft.setTextDatum(MC_DATUM);
  tft.drawString("CALIBRATED", screenW / 2, screenH / 2, 4);
  delay(800);
}

static bool readTouchScreen(int16_t& sx, int16_t& sy) {
  uint16_t rx = 0, ry = 0;
  if (!sampleRaw(rx, ry)) return false;
  mapToScreen(rx, ry, sx, sy);

  static uint32_t lastLog = 0;
  if (millis() - lastLog > 250) {
    Serial.print("touch raw=("); Serial.print(rx);
    Serial.print(','); Serial.print(ry);
    Serial.print(") screen=("); Serial.print(sx);
    Serial.print(','); Serial.print(sy); Serial.println(')');
    lastLog = millis();
  }
  return true;
}

static void initTouch() {
  touchSpi.begin(XPT2046_CLK, XPT2046_MISO, XPT2046_MOSI, XPT2046_CS);
  touch.begin(touchSpi);
  touch.setRotation(1);  // raw values stay in panel-native space; orientation is handled in mapToScreen

  const bool haveCal = loadCalibration(touchCal, currentRotation);
  if (haveCal) {
    Serial.print("Touch cal loaded rot="); Serial.print(currentRotation);
    Serial.print(" swap="); Serial.print(touchCal.swapAxes ? 1 : 0);
    Serial.print(" srcX=["); Serial.print(touchCal.srcXMin); Serial.print(',');
    Serial.print(touchCal.srcXMax); Serial.print("] srcY=[");
    Serial.print(touchCal.srcYMin); Serial.print(',');
    Serial.print(touchCal.srcYMax); Serial.println(']');
  } else {
    Serial.print("Touch cal: no saved cal for rot=");
    Serial.print(currentRotation);
    Serial.println(" — auto-running calibration wizard now");
    runTouchCalibrationWizard();
    return;
  }

  // Held touch (≥1.5 s within first 2 s of boot) → trigger calibration wizard.
  const uint32_t holdStart = millis();
  uint32_t touchStart = 0;
  while (millis() - holdStart < 2000) {
    if (touch.touched()) {
      if (touchStart == 0) touchStart = millis();
      if (millis() - touchStart > 1500) {
        runTouchCalibrationWizard();
        return;
      }
    } else {
      touchStart = 0;
    }
    delay(50);
  }
}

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

  // Note: GPIO 32 and 33 are reserved for touch (MOSI/CS) — must NOT probe them
  const uint8_t fallbackBacklightPins[] = {21, 27, 4};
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

void readTouch(lv_indev_drv_t*, lv_indev_data_t* data) {
  int16_t sx = 0, sy = 0;
  if (readTouchScreen(sx, sy)) {
    data->point.x = sx;
    data->point.y = sy;
    data->state = LV_INDEV_STATE_PR;
    return;
  }
  data->state = LV_INDEV_STATE_REL;
}

void initDisplay() {
  Serial.print("Rotation locked to landscape="); Serial.println(currentRotation);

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
  tft.setRotation(currentRotation);

  const uint16_t screenW = (currentRotation == 0 || currentRotation == 2) ? 240 : 320;
  const uint16_t screenH = (currentRotation == 0 || currentRotation == 2) ? 320 : 240;

  showBootTestPattern();

  lv_init();
  lv_disp_draw_buf_init(&drawBuffer, lvBuffer, nullptr, 320 * 12);

  static lv_disp_drv_t displayDriver;
  lv_disp_drv_init(&displayDriver);
  displayDriver.hor_res = screenW;
  displayDriver.ver_res = screenH;
  displayDriver.flush_cb = flushDisplay;
  displayDriver.draw_buf = &drawBuffer;
  lv_disp_drv_register(&displayDriver);

  initTouch();
  static lv_indev_drv_t inputDriver;
  lv_indev_drv_init(&inputDriver);
  inputDriver.type = LV_INDEV_TYPE_POINTER;
  inputDriver.read_cb = readTouch;
  lv_indev_drv_register(&inputDriver);
  Serial.print("Touch enabled (HSPI) CS=");
  Serial.print(XPT2046_CS);
  Serial.print(" IRQ=");
  Serial.println(XPT2046_IRQ);

  display_ui::init(screenW, screenH);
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

// No-op stub — rotation toggle was removed but the symbol stays so older callers compile.
// Kept in case we revisit per-unit portrait support later.
void requestRotationToggle() {
  Serial.println("Rotation toggle disabled — landscape only");
}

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
