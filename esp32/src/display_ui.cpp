#include "display_ui.h"

#include <Arduino.h>
#include <ctype.h>
#include <lvgl.h>
#include <string.h>
#include <time.h>

namespace display_ui {
namespace {

enum class ScreenMode : uint8_t {
  Hero = 0,
  List = 1,
  Stats = 2,
};

constexpr uint16_t kScreenWidth = 320;
constexpr uint16_t kScreenHeight = 240;
constexpr uint16_t kHeaderHeight = 22;
constexpr uint16_t kTabHeight = 28;
constexpr int16_t kMascotScale = 4;
// Local time offset for "WEEK" reset date display. Bangkok = UTC+7.
// Change here if you're not in Asia/Bangkok.
constexpr int32_t kLocalTzOffsetSec = 7 * 3600;

ScreenMode screenMode = ScreenMode::Hero;
uint8_t selectedProvider = 0;
uint8_t mascotFrame = 0;  // 0 or 1, toggled by LVGL timer for idle animation
SystemStatusData latestStatus = {};
bool hasStatus = false;

// 5 mascot moods mapped from REMAINING % (high % remaining = happy, dying = dead).
// Mirrors frontend/src/lib/mascot.ts so the on-device art matches the dashboard preview.
enum class MoodKey : uint8_t { Happy = 0, Chill, Tired, Worried, Dead };

struct MascotPalette {
  lv_color_t B;  // body main (brand color)
  lv_color_t L;  // body light highlight
  lv_color_t D;  // body dark shadow
};

struct MascotState {
  lv_obj_t* container;
  MoodKey mood;
  MascotPalette palette;
  int16_t scale;
};
MascotState mascotState = {nullptr, MoodKey::Dead, {lv_color_hex(0xFFFFFF), lv_color_hex(0xFFFFFF), lv_color_hex(0xFFFFFF)}, 4};

void render();
void drawMascotPixels(lv_obj_t* container, int16_t scale, MoodKey mood, const MascotPalette& palette);

void animTick(lv_timer_t*) {
  mascotFrame ^= 1;
  if (mascotState.container == nullptr) return;
  lv_obj_clean(mascotState.container);
  drawMascotPixels(mascotState.container, mascotState.scale, mascotState.mood, mascotState.palette);
}

lv_color_t brandColor(ProviderId id) {
  switch (id) {
    case ProviderId::Claude:
      return lv_color_hex(0xD97757);
    case ProviderId::Codex:
      return lv_color_hex(0x10A37F);
    case ProviderId::Gemini:
      return lv_color_hex(0x4285F4);
  }
  return lv_color_hex(0x8A9692);
}

lv_color_t brandDarkColor(ProviderId id) {
  switch (id) {
    case ProviderId::Claude:
      return lv_color_hex(0x8B4A36);
    case ProviderId::Codex:
      return lv_color_hex(0x0A6B53);
    case ProviderId::Gemini:
      return lv_color_hex(0x1A5BC4);
  }
  return lv_color_hex(0x30363D);
}

// Matches PROVIDER_META[*].colorLight in frontend/src/lib/providers.ts.
lv_color_t brandLightColor(ProviderId id) {
  switch (id) {
    case ProviderId::Claude:
      return lv_color_hex(0xF4B89E);
    case ProviderId::Codex:
      return lv_color_hex(0x4FD9B0);
    case ProviderId::Gemini:
      return lv_color_hex(0x8AB4F8);
  }
  return lv_color_hex(0xCFD6E4);
}

MascotPalette paletteFor(ProviderId id) {
  return {brandColor(id), brandLightColor(id), brandDarkColor(id)};
}

lv_color_t statusColor(ProviderStatus status) {
  switch (status) {
    case ProviderStatus::Normal:
      return lv_color_hex(0x58D68D);
    case ProviderStatus::Warning:
      return lv_color_hex(0xF5C542);
    case ProviderStatus::Critical:
      return lv_color_hex(0xFF6B57);
    case ProviderStatus::Offline:
      return lv_color_hex(0x6B7280);
  }
  return lv_color_hex(0x6B7280);
}

const char* providerShortName(ProviderId id) {
  switch (id) {
    case ProviderId::Claude:
      return "CLD";
    case ProviderId::Codex:
      return "CDE";
    case ProviderId::Gemini:
      return "GEM";
  }
  return "---";
}

const char* providerLongName(ProviderId id) {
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

// Pretty-print the active model id (e.g. "claude-opus-4-7") onto a short label
// like "OPUS 4.7". Falls back to the generic provider name if model is empty.
void formatModelLabel(const ProviderData& provider, char* out, size_t outLen) {
  if (provider.model[0] == '\0') {
    snprintf(out, outLen, "%s", providerLongName(provider.id));
    return;
  }
  const char* m = provider.model;
  // Common case: "claude-opus-4-7" / "claude-sonnet-4-6" / "claude-haiku-4-5"
  if (strncmp(m, "claude-", 7) == 0) {
    const char* tail = m + 7;
    // Find family ("opus"/"sonnet"/"haiku") and version chunk after it.
    const char* dash = strchr(tail, '-');
    if (dash) {
      const size_t famLen = dash - tail;
      char fam[12] = {0};
      strncpy(fam, tail, famLen < sizeof(fam) - 1 ? famLen : sizeof(fam) - 1);
      for (char* p = fam; *p; p++) *p = toupper(*p);
      // Replace remaining dashes with a single dot to compact "4-7" → "4.7"
      char ver[12] = {0};
      const char* src = dash + 1;
      size_t vi = 0;
      for (; *src && vi < sizeof(ver) - 1; src++) {
        ver[vi++] = (*src == '-') ? '.' : *src;
      }
      snprintf(out, outLen, "CLAUDE %s %s", fam, ver);
      return;
    }
  }
  // Gemini formatting: "gemini-3.5-flash-low" -> "GEMINI 3.5 FLASH (LOW)"
  if (strncmp(m, "gemini-", 7) == 0) {
    const char* tail = m + 7;
    char temp[32] = {0};
    snprintf(temp, sizeof(temp), "%s", tail);
    for (char* p = temp; *p; p++) {
      if (*p == '-') *p = ' ';
      *p = toupper(*p);
    }
    size_t len = strlen(temp);
    if (len > 4 && strcmp(temp + len - 4, " LOW") == 0) {
      temp[len - 4] = '\0';
      snprintf(out, outLen, "GEMINI %s (LOW)", temp);
    } else if (len > 5 && strcmp(temp + len - 5, " HIGH") == 0) {
      temp[len - 5] = '\0';
      snprintf(out, outLen, "GEMINI %s (HIGH)", temp);
    } else if (len > 10 && strcmp(temp + len - 10, " EXTRA LOW") == 0) {
      temp[len - 10] = '\0';
      snprintf(out, outLen, "GEMINI %s (LOW)", temp);
    } else {
      snprintf(out, outLen, "GEMINI %s", temp);
    }
    return;
  }
  // Generic fallback: just upper-case + truncate.
  snprintf(out, outLen, "%s", m);
  for (char* p = out; *p; p++) *p = toupper(*p);
}

const char* moodText(MoodKey mood) {
  switch (mood) {
    case MoodKey::Happy:   return "HAPPY";
    case MoodKey::Chill:   return "CHILL";
    case MoodKey::Tired:   return "TIRED";
    case MoodKey::Worried: return "WORRY";
    case MoodKey::Dead:    return "DEAD";
  }
  return "DEAD";
}

// Mirrors getMood(pct) in frontend/src/lib/mascot.ts — pct is REMAINING %.
// Codex already sends remaining %. Other providers still send used %, so invert.
uint8_t remainingPercentForProvider(const ProviderData& provider) {
  if (provider.id == ProviderId::Codex) {
    return provider.usagePercent;
  }
  return static_cast<uint8_t>(100 - static_cast<int>(provider.usagePercent));
}

MoodKey moodForProvider(const ProviderData& provider) {
  if (provider.status == ProviderStatus::Offline) return MoodKey::Dead;
  const int remaining = remainingPercentForProvider(provider);
  if (remaining >= 75) return MoodKey::Happy;
  if (remaining >= 50) return MoodKey::Chill;
  if (remaining >= 25) return MoodKey::Tired;
  if (remaining >= 10) return MoodKey::Worried;
  return MoodKey::Dead;
}

ProviderData fallbackProvider(uint8_t index) {
  static const char* names[] = {"CLAUDE", "CODEX", "GEMINI"};
  ProviderData provider = {};
  provider.id = index == 0 ? ProviderId::Claude : (index == 1 ? ProviderId::Codex : ProviderId::Gemini);
  provider.displayName = names[index];
  provider.usagePercent = 0;
  provider.limit = 0;
  provider.remaining = 0;
  provider.status = ProviderStatus::Offline;
  provider.sessionResetUnix = 0;
  provider.weeklyPercent = 0xFF;
  provider.weeklyResetUnix = 0;
  provider.contextPercent = 0xFF;
  provider.model[0] = '\0';
  return provider;
}

ProviderData providerAt(uint8_t index) {
  if (hasStatus && index < latestStatus.providerCount) {
    return latestStatus.providers[index];
  }
  return fallbackProvider(index);
}

uint8_t clampProviderIndex(uint8_t index) {
  if (index > 2) {
    return 2;
  }
  return index;
}

void setText(lv_obj_t* label, lv_color_t color, const lv_font_t* font = LV_FONT_DEFAULT) {
  lv_obj_set_style_text_color(label, color, 0);
  lv_obj_set_style_text_font(label, font, 0);
  lv_obj_set_style_text_letter_space(label, 0, 0);
}

void stylePanel(lv_obj_t* panel, lv_color_t borderColor = lv_color_hex(0xB8C0CC)) {
  lv_obj_remove_style_all(panel);
  lv_obj_set_style_bg_color(panel, lv_color_hex(0x101722), 0);
  lv_obj_set_style_bg_opa(panel, LV_OPA_COVER, 0);
  lv_obj_set_style_border_width(panel, 2, 0);
  lv_obj_set_style_border_color(panel, borderColor, 0);
  lv_obj_set_style_radius(panel, 0, 0);
  lv_obj_set_style_pad_all(panel, 7, 0);
}

void styleSmallButton(lv_obj_t* button, bool active, lv_color_t activeColor) {
  lv_obj_remove_style_all(button);
  lv_obj_set_style_bg_color(button, active ? activeColor : lv_color_hex(0x0B0F15), 0);
  lv_obj_set_style_bg_opa(button, LV_OPA_COVER, 0);
  lv_obj_set_style_border_width(button, 1, 0);
  lv_obj_set_style_border_color(button, active ? lv_color_hex(0xF5F7FA) : lv_color_hex(0x475569), 0);
  lv_obj_set_style_radius(button, 0, 0);
  lv_obj_set_style_pad_all(button, 0, 0);
}

lv_obj_t* addLabel(lv_obj_t* parent, const char* text, int16_t x, int16_t y, lv_color_t color,
                   const lv_font_t* font = LV_FONT_DEFAULT) {
  lv_obj_t* label = lv_label_create(parent);
  lv_label_set_text(label, text);
  setText(label, color, font);
  lv_obj_set_pos(label, x, y);
  return label;
}

void addBox(lv_obj_t* parent, int16_t x, int16_t y, int16_t w, int16_t h, lv_color_t color) {
  lv_obj_t* box = lv_obj_create(parent);
  lv_obj_remove_style_all(box);
  lv_obj_set_pos(box, x, y);
  lv_obj_set_size(box, w, h);
  lv_obj_set_style_bg_color(box, color, 0);
  lv_obj_set_style_bg_opa(box, LV_OPA_COVER, 0);
  lv_obj_set_style_radius(box, 0, 0);
}

void modeButtonEvent(lv_event_t* event) {
  screenMode = static_cast<ScreenMode>(reinterpret_cast<uintptr_t>(lv_event_get_user_data(event)));
  render();
}

void providerButtonEvent(lv_event_t* event) {
  selectedProvider = clampProviderIndex(static_cast<uint8_t>(reinterpret_cast<uintptr_t>(lv_event_get_user_data(event))));
  render();
}

void renderHeader(lv_obj_t* screen, const char* title, lv_color_t accent, uint8_t headerPct) {
  lv_obj_t* bar = lv_obj_create(screen);
  lv_obj_remove_style_all(bar);
  lv_obj_set_size(bar, kScreenWidth, kHeaderHeight);
  lv_obj_set_pos(bar, 0, 0);
  lv_obj_set_style_bg_color(bar, lv_color_hex(0x05080D), 0);
  lv_obj_set_style_bg_opa(bar, LV_OPA_COVER, 0);

  addLabel(bar, hasStatus ? "WI LIVE" : "WI ----", 6, 4, lv_color_hex(0xF8FAFC));

  lv_obj_t* titleLabel = addLabel(bar, title, 94, 4, accent);
  lv_obj_set_width(titleLabel, 92);
  lv_obj_set_style_text_align(titleLabel, LV_TEXT_ALIGN_CENTER, 0);

  lv_obj_t* hdrPct = lv_label_create(bar);
  lv_label_set_text_fmt(hdrPct, "%u%%", headerPct);
  setText(hdrPct, lv_color_hex(0xF8FAFC));
  lv_obj_set_pos(hdrPct, 280, 4);

  const char* labels[] = {"A", "B", "C"};
  for (uint8_t i = 0; i < 3; i++) {
    lv_obj_t* button = lv_btn_create(bar);
    const bool active = static_cast<uint8_t>(screenMode) == i;
    styleSmallButton(button, active, accent);
    lv_obj_set_size(button, 22, 17);
    lv_obj_set_pos(button, 194 + (i * 25), 2);
    lv_obj_set_ext_click_area(button, 8);
    lv_obj_add_event_cb(button, modeButtonEvent, LV_EVENT_CLICKED, reinterpret_cast<void*>(static_cast<uintptr_t>(i)));

    lv_obj_t* label = lv_label_create(button);
    lv_label_set_text(label, labels[i]);
    setText(label, lv_color_hex(0xF8FAFC));
    lv_obj_center(label);
  }
}

void renderProviderTabs(lv_obj_t* screen) {
  const uint16_t tabY = kScreenHeight - kTabHeight;
  const uint16_t tabW = kScreenWidth / 3;
  for (uint8_t i = 0; i < 3; i++) {
    const ProviderData provider = providerAt(i);
    const bool active = i == selectedProvider;
    lv_obj_t* tab = lv_btn_create(screen);
    styleSmallButton(tab, active, active ? brandColor(provider.id) : lv_color_hex(0x475569));
    lv_obj_set_size(tab, tabW, kTabHeight);
    lv_obj_set_pos(tab, i * tabW, tabY);
    lv_obj_add_event_cb(tab, providerButtonEvent, LV_EVENT_CLICKED, reinterpret_cast<void*>(static_cast<uintptr_t>(i)));

    lv_obj_t* label = lv_label_create(tab);
    lv_label_set_text(label, providerShortName(provider.id));
    setText(label, active ? lv_color_hex(0x0B0F15) : lv_color_hex(0xF8FAFC));
    lv_obj_center(label);
  }
}

void renderProgressBar(lv_obj_t* parent, int16_t x, int16_t y, int16_t w, int16_t h,
                       uint8_t value, lv_color_t accent) {
  lv_obj_t* frame = lv_obj_create(parent);
  lv_obj_remove_style_all(frame);
  lv_obj_set_pos(frame, x, y);
  lv_obj_set_size(frame, w, h);
  lv_obj_set_style_bg_color(frame, lv_color_hex(0x05080D), 0);
  lv_obj_set_style_bg_opa(frame, LV_OPA_COVER, 0);
  lv_obj_set_style_border_width(frame, 2, 0);
  lv_obj_set_style_border_color(frame, lv_color_hex(0xCFD6E4), 0);
  lv_obj_set_style_radius(frame, 0, 0);

  const int16_t fillWidth = ((w - 8) * value) / 100;
  if (fillWidth > 0) {
    addBox(frame, 4, 4, fillWidth, h - 8, accent);
  }
}

// ── Mascot pixel art (ported 1:1 from frontend/src/lib/mascot.ts) ─────────────
// Each frame is exactly 20 lines × 20 chars. '.' = transparent.
// Char palette (same chars as frontend):
//   B=body main, L=body light, D=body dark, A=antenna stem, T=antenna tip,
//   W=eye white, E=pupil, M=mouth dark, m=mouth pink, S=sparkle, ~=sweat/tear,
//   r=cheek blush, x=dead-eye cross, O=worried mouth.

static const char* const happy0[20] = {
  "..........T.........",
  "..........A.........",
  "..........A.........",
  "........DDBDD.......",
  "......DDLLLBBBD.....",
  ".....DLLLLLLBBBD....",
  "....DLLLLLLLLBBBD...",
  "...DLLLLLLLLLLLBBD..",
  "...DLLWWLLLLWWLLBD..",
  "...DLLWELLLLWELLBD..",
  "...DLLWWLLLLWWLLBD..",
  "...DLLLLLLLLLLLBBD..",
  "...DLLLMMMMMMLLBBD..",
  "....DLLLMmmmMLBBD...",
  ".....DLLLMMMLBBD....",
  "......DDLLLBBBD.....",
  "........DDBDD.......",
  ".........DBD........",
  "........D...D.......",
  ".......D.....D......",
};
static const char* const happy1[20] = {
  "..........T.........",
  ".........TAT........",
  "..........A.........",
  "........DDBDD.......",
  "......DDLLLBBBD..S..",
  ".....DLLLLLLBBBD....",
  "....DLLLLLLLLBBBD...",
  "...DLLLLLLLLLLLBBD..",
  "...DLLWWLLLLWWLLBD..",
  "...DLLWELLLLWELLBD..",
  ".S.DLLWWLLLLWWLLBD..",
  "...DLLLLrrLLrLLLBD..",
  "...DLLMMMMMMMMLBBD..",
  "....DLMmmmmmmMBBD...",
  ".....DLLMMMMLBBD....",
  "......DDLLLBBBD.....",
  "........DDBDD.......",
  ".........DBD........",
  ".......DD...DD......",
  "......D.......D.....",
};
static const char* const chill0[20] = {
  "..........T.........",
  "..........A.........",
  "..........A.........",
  "........DDBDD.......",
  "......DDLLLBBBD.....",
  ".....DLLLLLLBBBD....",
  "....DLLLLLLLLBBBD...",
  "...DLLLLLLLLLLLBBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLLEELLLLEELLBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLLLLLLLLLLLBBD..",
  "...DLLLLMMMMLLLBBD..",
  "....DLLLLLLLLLBBD...",
  ".....DLLLLLLLBBD....",
  "......DDLLLBBBD.....",
  "........DDBDD.......",
  ".........DBD........",
  "........D...D.......",
  ".......D.....D......",
};
static const char* const chill1[20] = {
  "..........T.........",
  "..........A.........",
  "..........A.........",
  "..........A.........",
  "........DDBDD.......",
  "......DDLLLBBBD.....",
  ".....DLLLLLLBBBD....",
  "....DLLLLLLLLBBBD...",
  "...DLLLLLLLLLLLBBD..",
  "...DLLEELLLLEELLBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLLLLLLLLLLLBBD..",
  "...DLLLLMMMMLLLBBD..",
  "....DLLLLLLLLLBBD...",
  ".....DLLLLLLLBBD....",
  "......DDLLLBBBD.....",
  "........DDBDD.......",
  ".........DBD........",
  "........D...D.......",
  ".......D.....D......",
};
static const char* const tired0[20] = {
  "..........T.........",
  "..........A.........",
  ".........DBD........",
  ".......DDLLBDD......",
  ".....DDLLLLLBBBD....",
  "....DLLLLLLLLBBBD...",
  "...DLLLLLLLLLLLBBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLL~~~LLL~~~LBD..",
  "...DLLEEELLLEEELBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLLLLMMMMLLLLBD..",
  "....DLLLLLLLLLBBD...",
  ".....DLLLLLLLBBD....",
  "......DDLLLBBBD.....",
  "........DDBDD.......",
  "........D...D.......",
  ".......D.....D......",
};
static const char* const tired1[20] = {
  "..........T.........",
  "..........A.........",
  ".........DBD........",
  ".......DDLLBDD......",
  ".....DDLLLLLBBBD....",
  "....DLLLLLLLLBBBD...",
  "...DLLLLLLLLLLLBBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLL---LLL---LBD..",
  "...DLLEEELLLEEELBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLLLLMMMMMMLLBD..",
  "...DLLLMmmmmmMLLBD..",
  "....DLLMmmmmmMLBBD..",
  ".....DLLMMMMMLBBD...",
  "......DDLLLBBBD.....",
  "........DDBDD.......",
  "........D...D.......",
  ".......D.....D......",
};
static const char* const worried0[20] = {
  "..........T.........",
  "..........A.........",
  "..........A.........",
  "........DDBDD.......",
  "......DDLLLBBBD.....",
  ".....DLLLLLLBBBD....",
  "....DLLLLLLLLBBBD...",
  "...DLLLLLLLLLLLBBD..",
  "...DLWWWLLLLWWWLBD..",
  "...DLWEWLLLLWEWLBD..",
  "...DLWWWLLLLWWWLB~..",
  "...DLLLLLLLLLLLBB~..",
  "...DLLLLMMMMLLLBB~..",
  "....DLLLLLLLLLBBD~..",
  ".....DLLLLLLLBBD....",
  "......DDLLLBBBD.....",
  "........DDBDD.......",
  ".........DBD........",
  "........D...D.......",
  ".......D.....D......",
};
static const char* const worried1[20] = {
  "..........T.........",
  "..........A.........",
  "..........A.........",
  "........DDBDD.......",
  "......DDLLLBBBD.....",
  ".....DLLLLLLBBBD....",
  "....DLLLLLLLLBBBD...",
  "...DLLLLLLLLLLLBBD..",
  "...DLWWWLLLLWWWLBD..",
  "...DLWEWLLLLWEWLBD..",
  "...DLWWWLLLLWWWLBD..",
  "...DLLLLLLLLLLLBB~..",
  "...DLLLLOOOOLLLBB~~.",
  "....DLLLLLLLLLBBD.~.",
  ".....DLLLLLLLBBD....",
  "......DDLLLBBBD.....",
  "........DDBDD.......",
  ".........DBD........",
  "........D...D.......",
  ".......D.....D......",
};
static const char* const dead0[20] = {
  "..........T.........",
  "..........A.........",
  "..........A.........",
  "........DDBDD.......",
  "......DDLLLBBBD.....",
  ".....DLLLLLLBBBD....",
  "....DLLLLLLLLBBBD...",
  "...DLLLLLLLLLLLBBD..",
  "...DLxLxLLLLxLxLBD..",
  "...DLLxLLLLLLxLLBD..",
  "...DLxLxLLLLxLxLBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLLLMMMMMMLLLBD..",
  "....DLLMmmmmMLLBD...",
  ".....DLLmmmmLBBD....",
  "......DDmmmBBBD.....",
  "........DDBDD.......",
  ".........DBD........",
  "........D...D.......",
  ".......D.....D......",
};
static const char* const dead1[20] = {
  "..........T.........",
  "..........A.........",
  "..........A.........",
  "........DDBDD.......",
  "......DDLLLBBBD.....",
  ".....DLLLLLLBBBD....",
  "....DLLLLLLLLBBBD...",
  "...DLLLLLLLLLLLBBD..",
  "...DLxLxLLLLxLxLBD..",
  "...DLLxLLLLLLxLLBD..",
  "...DLxLxLLLLxLxLBD..",
  "...DLLLLLLLLLLLLBD..",
  "...DLLLMMMMMMLLLBD..",
  "....DLLMmmmmMLLBD...",
  ".....DLLMmmmLBBD....",
  "......DDLmmBBBD.....",
  "........DDBDD.......",
  ".........DBD........",
  "........D...D.......",
  ".......D.....D......",
};

static const char* const* const MASCOT_FRAMES[5][2] = {
  {happy0,   happy1},
  {chill0,   chill1},
  {tired0,   tired1},
  {worried0, worried1},
  {dead0,    dead1},
};

static lv_color_t colorForChar(char c, const MascotPalette& p) {
  switch (c) {
    case 'B': return p.B;
    case 'L': return p.L;
    case 'D': return p.D;
    case 'A': return lv_color_hex(0x30363D);
    case 'T': return lv_color_hex(0xF0C419);
    case 'W': return lv_color_hex(0xFFFFFF);
    case 'E': return lv_color_hex(0x0D1117);
    case 'M': return lv_color_hex(0x0D1117);
    case 'm': return lv_color_hex(0xFF7B72);
    case 'S': return lv_color_hex(0xF0C419);
    case '~': return lv_color_hex(0x79C0FF);
    case 'r': return lv_color_hex(0xFF7B72);
    case 'x': return lv_color_hex(0xF85149);
    case 'O': return lv_color_hex(0x0D1117);
    case '-': return lv_color_hex(0x0D1117);  // tired-1 closed-eye line
    default:  return lv_color_hex(0xFF00FF);  // sentinel — should never render
  }
}

void drawMascotPixels(lv_obj_t* container, int16_t scale, MoodKey mood, const MascotPalette& palette) {
  const uint8_t moodIdx = static_cast<uint8_t>(mood);
  const uint8_t frameIdx = mascotFrame & 1;
  const char* const* frame = MASCOT_FRAMES[moodIdx][frameIdx];

  for (uint8_t row = 0; row < 20; row++) {
    const char* line = frame[row];
    for (uint8_t col = 0; col < 20; col++) {
      const char ch = line[col];
      if (ch == '.' || ch == ' ' || ch == '\0') continue;
      addBox(container, col * scale, row * scale, scale, scale, colorForChar(ch, palette));
    }
  }
}

void renderMascot(lv_obj_t* parent, int16_t x, int16_t y, int16_t scale, MoodKey mood, const MascotPalette& palette) {
  lv_obj_t* container = lv_obj_create(parent);
  lv_obj_remove_style_all(container);
  lv_obj_set_pos(container, x, y);
  lv_obj_set_size(container, 20 * scale, 20 * scale);
  lv_obj_set_style_bg_opa(container, LV_OPA_TRANSP, 0);
  lv_obj_clear_flag(container, LV_OBJ_FLAG_CLICKABLE);
  drawMascotPixels(container, scale, mood, palette);
  mascotState = {container, mood, palette, scale};
}

void renderHero(lv_obj_t* screen) {
  const ProviderData provider = providerAt(selectedProvider);
  const lv_color_t accent = brandColor(provider.id);
  const MoodKey mood = moodForProvider(provider);
  const MascotPalette palette = paletteFor(provider.id);

  renderHeader(screen, providerShortName(provider.id), accent, provider.usagePercent);

  lv_obj_t* namePanel = lv_obj_create(screen);
  stylePanel(namePanel);
  lv_obj_set_size(namePanel, 188, 25);
  lv_obj_set_pos(namePanel, 66, 29);
  lv_obj_t* name = lv_label_create(namePanel);
  char modelLabel[40];
  formatModelLabel(provider, modelLabel, sizeof(modelLabel));
  lv_label_set_text(name, modelLabel);
  setText(name, lv_color_hex(0xF8FAFC));
  lv_obj_center(name);

  // 20x20 mascot at scale=4 = 80x80; centered horizontally on screen.
  renderMascot(screen, 120, 58, kMascotScale, mood, palette);

  lv_obj_t* pct = addLabel(screen, "", 136, 153, accent);
  lv_label_set_text_fmt(pct, "%u%%", provider.usagePercent);

  addLabel(screen, moodText(mood), 142, 185, lv_color_hex(0xB8C0CC));
  renderProgressBar(screen, 42, 196, 236, 12, provider.usagePercent, accent);
}

void renderListRow(lv_obj_t* screen, uint8_t index, int16_t y) {
  const ProviderData provider = providerAt(index);
  const lv_color_t accent = brandColor(provider.id);
  const bool active = index == selectedProvider;

  lv_obj_t* row = lv_btn_create(screen);
  styleSmallButton(row, active, brandDarkColor(provider.id));
  lv_obj_set_size(row, 290, 37);
  lv_obj_set_pos(row, 15, y);
  lv_obj_add_event_cb(row, providerButtonEvent, LV_EVENT_CLICKED, reinterpret_cast<void*>(static_cast<uintptr_t>(index)));

  addBox(row, 0, 0, 5, 37, accent);
  char modelLabel[40];
  formatModelLabel(provider, modelLabel, sizeof(modelLabel));
  lv_obj_t* name = addLabel(row, modelLabel, 14, 5, lv_color_hex(0xF8FAFC));
  lv_obj_set_width(name, 165);
  renderProgressBar(row, 14, 21, 220, 9, provider.usagePercent, accent);

  lv_obj_t* pct = lv_label_create(row);
  lv_label_set_text_fmt(pct, "%u%%", provider.usagePercent);
  setText(pct, lv_color_hex(0xF8FAFC));
  lv_obj_align(pct, LV_ALIGN_TOP_RIGHT, -8, 5);
}

void renderList(lv_obj_t* screen) {
  uint8_t maxPct = 0;
  for (uint8_t i = 0; i < 3; i++) {
    const uint8_t p = providerAt(i).usagePercent;
    if (p > maxPct) maxPct = p;
  }
  renderHeader(screen, "RATE LIMITS", lv_color_hex(0xD97757), maxPct);

  lv_obj_t* hero = lv_obj_create(screen);
  stylePanel(hero);
  lv_obj_set_size(hero, 84, 62);
  lv_obj_set_pos(hero, 15, 35);
  const ProviderData selected = providerAt(selectedProvider);
  renderMascot(hero, 22, 11, 2, moodForProvider(selected),
               paletteFor(selected.id));

  addLabel(screen, "ALL APIS", 112, 45, lv_color_hex(0xF8FAFC));
  addLabel(screen, hasStatus ? "SYNC LIVE" : "WAITING", 113, 66, lv_color_hex(0xB8C0CC));
  addLabel(screen, "TOUCH ROWS", 113, 80, lv_color_hex(0xB8C0CC));

  renderListRow(screen, 0, 109);
  renderListRow(screen, 1, 151);
  renderListRow(screen, 2, 193);
}

void renderStats(lv_obj_t* screen) {
  const ProviderData provider = providerAt(selectedProvider);
  const lv_color_t accent = brandColor(provider.id);
  const MoodKey mood = moodForProvider(provider);
  const MascotPalette palette = paletteFor(provider.id);

  renderHeader(screen, "GB-MODE", accent, provider.usagePercent);

  lv_obj_t* mascotPanel = lv_obj_create(screen);
  stylePanel(mascotPanel);
  lv_obj_set_size(mascotPanel, 158, 151);
  lv_obj_set_pos(mascotPanel, 10, 33);
  char modelLabel[40];
  formatModelLabel(provider, modelLabel, sizeof(modelLabel));
  addLabel(mascotPanel, modelLabel, 39, 5, lv_color_hex(0xF8FAFC));
  // 20x20 mascot at scale=4 = 80x80; centered horizontally in the 158-wide panel.
  renderMascot(mascotPanel, 39, 26, kMascotScale, mood, palette);
  addLabel(mascotPanel, moodText(mood), 63, 131, lv_color_hex(0xF8FAFC));

  lv_obj_t* usagePanel = lv_obj_create(screen);
  stylePanel(usagePanel, accent);
  lv_obj_set_size(usagePanel, 138, 68);
  lv_obj_set_pos(usagePanel, 174, 33);
  addLabel(usagePanel, "USAGE", 5, 3, lv_color_hex(0xB8C0CC));
  lv_obj_t* pct = lv_label_create(usagePanel);
  lv_label_set_text_fmt(pct, "%u%%", provider.usagePercent);
  setText(pct, accent);
  lv_obj_set_pos(pct, 5, 15);
  renderProgressBar(usagePanel, 55, 30, 76, 10, provider.usagePercent, accent);
  // Context window row — shows how full the current conversation's context is.
  lv_obj_t* ctxLabel = lv_label_create(usagePanel);
  if (provider.contextPercent != 0xFF) {
    lv_label_set_text_fmt(ctxLabel, "CTX %u%%", provider.contextPercent);
  } else {
    lv_label_set_text(ctxLabel, "CTX --");
  }
  setText(ctxLabel, lv_color_hex(0xB8C0CC));
  lv_obj_set_pos(ctxLabel, 5, 52);

  lv_obj_t* resetPanel = lv_obj_create(screen);
  stylePanel(resetPanel);
  lv_obj_set_size(resetPanel, 138, 40);
  lv_obj_set_pos(resetPanel, 174, 107);
  addLabel(resetPanel, "RESET IN", 5, 3, lv_color_hex(0xB8C0CC));
  // Countdown derived from sessionResetUnix and the device's notion of "now".
  // We approximate "now" from latestStatus.updatedAtMs offset since boot — not
  // perfect but good enough for an at-a-glance H:M readout.
  lv_obj_t* resetLabel = lv_label_create(resetPanel);
  if (provider.sessionResetUnix > 0 && latestStatus.serverTimeUnix > 0) {
    const uint32_t elapsedSinceUpdate =
      (millis() - latestStatus.updatedAtMs) / 1000UL;
    const uint32_t nowEst = latestStatus.serverTimeUnix + elapsedSinceUpdate;
    if (provider.sessionResetUnix > nowEst) {
      const uint32_t secs = provider.sessionResetUnix - nowEst;
      const uint32_t hh = secs / 3600;
      const uint32_t mm = (secs % 3600) / 60;
      lv_label_set_text_fmt(resetLabel, "%luH %02luM",
                            static_cast<unsigned long>(hh),
                            static_cast<unsigned long>(mm));
    } else {
      lv_label_set_text(resetLabel, "DUE");
    }
  } else {
    lv_label_set_text(resetLabel, "--H --M");
  }
  setText(resetLabel, lv_color_hex(0xF8FAFC));
  lv_obj_set_pos(resetLabel, 5, 18);

  // Weekly panel replaces the old REMAINING/tokens block: shows week % used
  // plus the reset date (MMM DD) if we have one from the backend.
  lv_obj_t* weekPanel = lv_obj_create(screen);
  stylePanel(weekPanel);
  lv_obj_set_size(weekPanel, 138, 44);
  lv_obj_set_pos(weekPanel, 174, 153);
  addLabel(weekPanel, "WEEK", 5, 3, lv_color_hex(0xB8C0CC));
  lv_obj_t* weekLine = lv_label_create(weekPanel);
  if (provider.weeklyPercent != 0xFF) {
    if (provider.weeklyResetUnix > 0) {
      static const char* const MONTHS[] = {"JAN","FEB","MAR","APR","MAY","JUN",
                                           "JUL","AUG","SEP","OCT","NOV","DEC"};
      const time_t t = static_cast<time_t>(provider.weeklyResetUnix) + kLocalTzOffsetSec;
      struct tm local;
      gmtime_r(&t, &local);
      lv_label_set_text_fmt(weekLine, "%u%% %s %02d",
                            provider.weeklyPercent, MONTHS[local.tm_mon], local.tm_mday);
    } else {
      lv_label_set_text_fmt(weekLine, "%u%%", provider.weeklyPercent);
    }
  } else {
    lv_label_set_text_fmt(weekLine, "REM %lu",
                          static_cast<unsigned long>(provider.remaining));
  }
  setText(weekLine, lv_color_hex(0xF8FAFC));
  lv_obj_set_pos(weekLine, 5, 20);

  renderProviderTabs(screen);
}

void render() {
  lv_obj_t* screen = lv_scr_act();
  lv_obj_clean(screen);
  // The screen wipe just freed the mascot container — clear the dangling pointer.
  mascotState.container = nullptr;
  lv_obj_set_style_bg_color(screen, lv_color_hex(0x0A0F16), 0);
  lv_obj_set_style_bg_opa(screen, LV_OPA_COVER, 0);

  switch (screenMode) {
    case ScreenMode::Hero:
      renderHero(screen);
      renderProviderTabs(screen);
      break;
    case ScreenMode::List:
      renderList(screen);
      break;
    case ScreenMode::Stats:
      renderStats(screen);
      break;
  }
}

}  // namespace

void init(uint16_t /*screenWidth*/, uint16_t /*screenHeight*/) {
  render();
  lv_timer_create(animTick, 600, nullptr);
}

void update(const SystemStatusData& status) {
  latestStatus = status;
  hasStatus = true;
  if (selectedProvider >= latestStatus.providerCount && latestStatus.providerCount > 0) {
    selectedProvider = latestStatus.providerCount - 1;
  }
  render();
}

}  // namespace display_ui
