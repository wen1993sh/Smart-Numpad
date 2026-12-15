#include <stdint.h>
#include <string.h>

#include "driver/i2s_std.h"
#include "esp_err.h"
#include "esp_log.h"
#include "sdkconfig.h"
#include "usb_device_uac.h"

enum {
    PIN_BCLK = 4,
    PIN_WS = 5,
    PIN_DATA = 6,
    RX_CHUNK_FRAMES = 120,
    I2S_FRAME_WORDS = 2,
    I2S_TIMEOUT_MS = 20,
};

_Static_assert(CONFIG_UAC_MIC_CHANNEL_NUM == 1, "USB mic must be mono");
_Static_assert(CONFIG_UAC_SAMPLE_RATE == 48000, "Expected 48 kHz");
_Static_assert(CONFIG_UAC_BYTES_PER_SAMPLE == sizeof(int16_t), "Expected PCM16");

static const char *TAG = "usb-mic";
static i2s_chan_handle_t mic_rx;
static int32_t rx_words[RX_CHUNK_FRAMES * I2S_FRAME_WORDS];

static void init_mic(void)
{
    i2s_chan_config_t channel = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_AUTO, I2S_ROLE_MASTER);
    channel.dma_desc_num = 6;
    channel.dma_frame_num = RX_CHUNK_FRAMES;
    ESP_ERROR_CHECK(i2s_new_channel(&channel, NULL, &mic_rx));

    // INMP441 needs two 32-bit slots per frame even with one microphone.
    i2s_std_config_t config = {
        .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(CONFIG_UAC_SAMPLE_RATE),
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_32BIT,
                                                       I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {
            .mclk = I2S_GPIO_UNUSED,
            .bclk = PIN_BCLK,
            .ws = PIN_WS,
            .dout = I2S_GPIO_UNUSED,
            .din = PIN_DATA,
        },
    };
    ESP_ERROR_CHECK(i2s_channel_init_std_mode(mic_rx, &config));
    ESP_ERROR_CHECK(i2s_channel_enable(mic_rx));
}

static esp_err_t read_mic(uint8_t *buffer, size_t length, size_t *bytes_read, void *context)
{
    (void)context;
    const size_t frame_bytes = sizeof(int32_t) * I2S_FRAME_WORDS;
    size_t offset = 0;
    memset(buffer, 0, length);
    while (length - offset >= sizeof(int16_t)) {
        size_t frames = (length - offset) / sizeof(int16_t);
        if (frames > RX_CHUNK_FRAMES) {
            frames = RX_CHUNK_FRAMES;
        }
        size_t received = 0;
        esp_err_t result = i2s_channel_read(mic_rx, rx_words, frames * frame_bytes,
                                           &received, I2S_TIMEOUT_MS);
        for (size_t i = 0; i < received / frame_bytes; ++i) {
            // L/R tied low selects the left slot. Use the upper 16 bits
            // of the left-aligned sample and ignore the undriven low bits.
            uint16_t pcm = (uint16_t)((uint32_t)rx_words[i * I2S_FRAME_WORDS] >> 16);
            buffer[offset++] = (uint8_t)pcm;
            buffer[offset++] = (uint8_t)(pcm >> 8);
        }
        if (result != ESP_OK || received < frames * frame_bytes) {
            break; // Any unread portion remains silence for this USB interval.
        }
    }
    *bytes_read = length;
    return ESP_OK;
}

void app_main(void)
{
    init_mic();
    uac_device_config_t usb = { .input_cb = read_mic };
    ESP_ERROR_CHECK(uac_device_init(&usb));
    ESP_LOGI(TAG, "Numpad USB Mic ready (48 kHz mono PCM16)");
}
