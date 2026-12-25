/* Claude Viewer: a dashboard for Claude plan limits. helper.py on the computer
 * writes the numbers to a file on the SD card; this app shows them and counts
 * down to the resets. */
#include "usage.h"

#include <furi.h>
#include <furi_hal_rtc.h>
#include <gui/gui.h>
#include <input/input.h>
#include <notification/notification_messages.h>
#include <storage/storage.h>

#define USAGE_FILE   APP_DATA_PATH("usage.txt")
#define READ_EVERY   3 /* seconds */
#define WARN_PERCENT 80
#define SITE         "github.com/tommfr38/"
#define PROJECT      "claude-viewer"

typedef struct {
    FuriMessageQueue* queue;
    FuriMutex* lock; /* guards usage */
    Usage usage;
    bool help; /* show the help page although there are numbers */
} App;

static void draw_centered(Canvas* canvas, int y, const char* text) {
    canvas_draw_str_aligned(canvas, 64, y, AlignCenter, AlignBottom, text);
}

static void draw_limit(Canvas* canvas, const UsageLimit* limit, int y, int bar, uint32_t now) {
    const uint32_t percent = usage_percent(limit, now);
    char text[16];
    canvas_draw_str(canvas, 0, y + 7, limit->name);
    snprintf(text, sizeof(text), "%lu%%", percent);
    canvas_draw_str_aligned(canvas, 64, y + 7, AlignRight, AlignBottom, text);
    if(limit->resets > now)
        usage_format_time(text, sizeof(text), limit->resets - now);
    else
        snprintf(text, sizeof(text), limit->resets ? "reset" : "not started");
    canvas_draw_str_aligned(canvas, 128, y + 7, AlignRight, AlignBottom, text);

    canvas_draw_frame(canvas, 0, y + 9, 128, bar);
    canvas_draw_box(canvas, 1, y + 10, (126 * percent + 99) / 100, bar - 2);
}

static void draw_help(Canvas* canvas) {
    canvas_set_font(canvas, FontPrimary);
    draw_centered(canvas, 9, "Get your numbers");
    canvas_set_font(canvas, FontSecondary);
    draw_centered(canvas, 20, "On your computer, go to");
    draw_centered(canvas, 30, SITE);
    draw_centered(canvas, 40, PROJECT);
    draw_centered(canvas, 51, "Start the helper there and");
    draw_centered(canvas, 61, "plug in the Flipper.");
}

static void draw_callback(Canvas* canvas, void* context) {
    App* app = context;
    furi_mutex_acquire(app->lock, FuriWaitForever);
    const Usage usage = app->usage;
    const bool help = app->help;
    furi_mutex_release(app->lock);
    const uint32_t now = furi_hal_rtc_get_timestamp();
    char text[24];

    if(help || !usage.count) {
        draw_help(canvas);
        return;
    }

    /* The top right corner takes turns: credits spent, age of old numbers. */
    char corner[2][24] = {0};
    size_t turns = 0;
    if(usage.spent[0]) snprintf(corner[turns++], sizeof(corner[0]), "Spent %s", usage.spent);
    if(now >= usage.updated + 11 * 60) { /* the helper missed two updates */
        usage_format_time(corner[turns], sizeof(corner[0]), now - usage.updated);
        strlcat(corner[turns++], " old", sizeof(corner[0]));
    }
    const char* right = turns ? corner[now / 3 % turns] : "";
    canvas_set_font(canvas, FontSecondary);
    canvas_draw_str_aligned(canvas, 128, 9, AlignRight, AlignBottom, right);
    const int room = 128 - canvas_string_width(canvas, right) - 3;

    canvas_set_font(canvas, FontPrimary);
    snprintf(text, sizeof(text), "Claude %s", usage.plan);
    if(text[7] >= 'a' && text[7] <= 'z') text[7] -= 'a' - 'A';
    canvas_draw_str(canvas, 0, 9, canvas_string_width(canvas, text) <= room ? text : text + 7);
    canvas_set_font(canvas, FontSecondary);

    const bool roomy = usage.count < 3;
    for(size_t i = 0; i < usage.count; i++)
        draw_limit(
            canvas, &usage.limit[i], roomy ? 15 + 26 * i : 13 + 17 * i, roomy ? 10 : 6, now);
}

static void input_callback(InputEvent* input, void* context) {
    App* app = context;
    furi_message_queue_put(app->queue, input, 0);
}

static bool read_file(Storage* storage, Usage* usage) {
    char text[256];
    File* file = storage_file_alloc(storage);
    size_t size = 0;
    if(storage_file_open(file, USAGE_FILE, FSAM_READ, FSOM_OPEN_EXISTING))
        size = storage_file_read(file, text, sizeof(text) - 1);
    storage_file_close(file);
    storage_file_free(file);
    text[size] = 0;
    return usage_parse(usage, text);
}

/* Buzzes when a limit gets nearly full, and when one starts over. */
static void
    check_alerts(NotificationApp* notifications, const Usage* old, const Usage* new, uint32_t now) {
    for(size_t i = 0; i < new->count&& i < old->count; i++) {
        const uint32_t before = usage_percent(&old->limit[i], now - 1);
        const uint32_t after = usage_percent(&new->limit[i], now);
        if(before < WARN_PERCENT && after >= WARN_PERCENT)
            notification_message(notifications, &sequence_double_vibro);
        else if(before && !after)
            notification_message(notifications, &sequence_single_vibro);
    }
}

int32_t claude_viewer_app(void* arg) {
    UNUSED(arg);
    App* app = malloc(sizeof(App));
    app->queue = furi_message_queue_alloc(8, sizeof(InputEvent));
    app->lock = furi_mutex_alloc(FuriMutexTypeNormal);
    Storage* storage = furi_record_open(RECORD_STORAGE);
    NotificationApp* notifications = furi_record_open(RECORD_NOTIFICATION);
    read_file(storage, &app->usage);

    ViewPort* view_port = view_port_alloc();
    view_port_draw_callback_set(view_port, draw_callback, app);
    view_port_input_callback_set(view_port, input_callback, app);
    Gui* gui = furi_record_open(RECORD_GUI);
    gui_add_view_port(gui, view_port, GuiLayerFullscreen);

    uint32_t last = furi_hal_rtc_get_timestamp();
    while(true) {
        InputEvent input;
        if(furi_message_queue_get(app->queue, &input, 250) == FuriStatusOk) {
            if(input.type != InputTypeShort) continue;
            const bool leave_help = app->help && app->usage.count;
            if(input.key == InputKeyBack && !leave_help) break;
            if(input.key == InputKeyBack || input.key == InputKeyOk) {
                furi_mutex_acquire(app->lock, FuriWaitForever);
                app->help = !app->help;
                furi_mutex_release(app->lock);
                view_port_update(view_port);
            }
            continue;
        }
        const uint32_t now = furi_hal_rtc_get_timestamp();
        if(now == last) continue;
        last = now;

        Usage usage = app->usage; /* only this thread changes it */
        if(now % READ_EVERY == 0) read_file(storage, &usage);
        check_alerts(notifications, &app->usage, &usage, now);
        furi_mutex_acquire(app->lock, FuriWaitForever);
        app->usage = usage;
        furi_mutex_release(app->lock);
        view_port_update(view_port);
    }

    gui_remove_view_port(gui, view_port);
    view_port_free(view_port);
    furi_record_close(RECORD_GUI);
    furi_record_close(RECORD_NOTIFICATION);
    furi_record_close(RECORD_STORAGE);
    furi_mutex_free(app->lock);
    furi_message_queue_free(app->queue);
    free(app);
    return 0;
}
