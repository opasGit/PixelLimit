#include "display_ui.h"

#include <lvgl.h>

namespace display_ui {
namespace {

struct ProviderRowWidgets {
  lv_obj_t* nameLabel;
  lv_obj_t* percentLabel;
  lv_obj_t* bar;
  lv_obj_t* statusLabel;
};

ProviderRowWidgets rows[3];
lv_obj_t* mascotLabel = nullptr;
lv_obj_t* connectionLabel = nullptr;

lv_color_t colorForStatus(ProviderStatus status) {
  switch (status) {
    case ProviderStatus::Normal:
      return lv_color_hex(0x41D18D);
    case ProviderStatus::Warning:
      return lv_color_hex(0xE5C14F);
    case ProviderStatus::Critical:
      return lv_color_hex(0xFF5F57);
    case ProviderStatus::Offline:
      return lv_color_hex(0x69716F);
  }
  return lv_color_hex(0x69716F);
}

const char* mascotForStatus(ProviderStatus status) {
  switch (status) {
    case ProviderStatus::Normal:
      return "[OK]";
    case ProviderStatus::Warning:
      return "[!]";
    case ProviderStatus::Critical:
      return "[!!]";
    case ProviderStatus::Offline:
      return "[--]";
  }
  return "[--]";
}

ProviderStatus worstStatus(const SystemStatusData& status) {
  ProviderStatus worst = ProviderStatus::Offline;
  int worstRank = 0;

  for (uint8_t index = 0; index < status.providerCount; index++) {
    int rank = 0;
    switch (status.providers[index].status) {
      case ProviderStatus::Critical:
        rank = 3;
        break;
      case ProviderStatus::Warning:
        rank = 2;
        break;
      case ProviderStatus::Normal:
        rank = 1;
        break;
      case ProviderStatus::Offline:
        rank = 0;
        break;
    }

    if (rank > worstRank) {
      worstRank = rank;
      worst = status.providers[index].status;
    }
  }

  return worst;
}

void createProviderRow(lv_obj_t* parent, uint8_t index) {
  lv_obj_t* row = lv_obj_create(parent);
  lv_obj_remove_style_all(row);
  lv_obj_set_size(row, LV_PCT(100), 46);
  lv_obj_set_flex_flow(row, LV_FLEX_FLOW_ROW);
  lv_obj_set_flex_align(row, LV_FLEX_ALIGN_START, LV_FLEX_ALIGN_CENTER, LV_FLEX_ALIGN_CENTER);
  lv_obj_set_style_pad_column(row, 6, 0);

  rows[index].nameLabel = lv_label_create(row);
  lv_obj_set_width(rows[index].nameLabel, 60);
  lv_obj_set_style_text_color(rows[index].nameLabel, lv_color_hex(0xF1F5F4), 0);
  lv_label_set_text(rows[index].nameLabel, "---");

  rows[index].bar = lv_bar_create(row);
  lv_obj_set_size(rows[index].bar, 118, 12);
  lv_bar_set_range(rows[index].bar, 0, 100);
  lv_bar_set_value(rows[index].bar, 0, LV_ANIM_OFF);

  rows[index].percentLabel = lv_label_create(row);
  lv_obj_set_width(rows[index].percentLabel, 36);
  lv_obj_set_style_text_align(rows[index].percentLabel, LV_TEXT_ALIGN_RIGHT, 0);
  lv_obj_set_style_text_color(rows[index].percentLabel, lv_color_hex(0xF1F5F4), 0);
  lv_label_set_text(rows[index].percentLabel, "0%");

  rows[index].statusLabel = lv_label_create(row);
  lv_obj_set_width(rows[index].statusLabel, 36);
  lv_obj_set_style_text_align(rows[index].statusLabel, LV_TEXT_ALIGN_RIGHT, 0);
  lv_label_set_text(rows[index].statusLabel, "[--]");
}

}  // namespace

void init() {
  lv_obj_t* screen = lv_scr_act();
  lv_obj_set_style_bg_color(screen, lv_color_hex(0x101414), 0);

  lv_obj_t* title = lv_label_create(screen);
  lv_label_set_text(title, "PixelLimit");
  lv_obj_set_style_text_color(title, lv_color_hex(0xF1F5F4), 0);
  lv_obj_set_style_text_font(title, LV_FONT_DEFAULT, 0);
  lv_obj_align(title, LV_ALIGN_TOP_LEFT, 12, 10);

  connectionLabel = lv_label_create(screen);
  lv_label_set_text(connectionLabel, "waiting");
  lv_obj_set_style_text_color(connectionLabel, lv_color_hex(0x8A9692), 0);
  lv_obj_align(connectionLabel, LV_ALIGN_TOP_RIGHT, -12, 14);

  lv_obj_t* list = lv_obj_create(screen);
  lv_obj_remove_style_all(list);
  lv_obj_set_size(list, 300, 150);
  lv_obj_align(list, LV_ALIGN_TOP_LEFT, 10, 42);
  lv_obj_set_flex_flow(list, LV_FLEX_FLOW_COLUMN);
  lv_obj_set_style_pad_row(list, 4, 0);

  for (uint8_t index = 0; index < 3; index++) {
    createProviderRow(list, index);
  }

  mascotLabel = lv_label_create(screen);
  lv_label_set_text(mascotLabel, "[--]");
  lv_obj_set_style_text_color(mascotLabel, lv_color_hex(0x69716F), 0);
  lv_obj_set_style_text_font(mascotLabel, LV_FONT_DEFAULT, 0);
  lv_obj_align(mascotLabel, LV_ALIGN_BOTTOM_MID, 0, -10);
}

void update(const SystemStatusData& status) {
  for (uint8_t index = 0; index < 3; index++) {
    if (index >= status.providerCount) {
      lv_label_set_text(rows[index].nameLabel, "---");
      lv_label_set_text(rows[index].percentLabel, "0%");
      lv_label_set_text(rows[index].statusLabel, "[--]");
      lv_bar_set_value(rows[index].bar, 0, LV_ANIM_OFF);
      continue;
    }

    const ProviderData& provider = status.providers[index];
    const lv_color_t statusColor = colorForStatus(provider.status);

    lv_label_set_text(rows[index].nameLabel, provider.displayName);
    lv_label_set_text_fmt(rows[index].percentLabel, "%u%%", provider.usagePercent);
    lv_label_set_text(rows[index].statusLabel, mascotForStatus(provider.status));
    lv_obj_set_style_text_color(rows[index].statusLabel, statusColor, 0);
    lv_obj_set_style_bg_color(rows[index].bar, lv_color_hex(0x26302E), LV_PART_MAIN);
    lv_obj_set_style_bg_color(rows[index].bar, statusColor, LV_PART_INDICATOR);
    lv_bar_set_value(rows[index].bar, provider.usagePercent, LV_ANIM_OFF);
  }

  const ProviderStatus mood = worstStatus(status);
  lv_label_set_text(mascotLabel, mascotForStatus(mood));
  lv_obj_set_style_text_color(mascotLabel, colorForStatus(mood), 0);
  lv_label_set_text(connectionLabel, status.connected ? "live" : "offline");
}

}  // namespace display_ui
