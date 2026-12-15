#include <stdio.h>
#include "driver/i2s_std.h"
#include "driver/uart.h"
#include "esp_heap_caps.h"
#include "esp_rom_crc.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

enum { PIN_BCLK=4, PIN_WS=5, PIN_DATA=6, RX_CHUNK_FRAMES=160,
       I2S_FRAME_WORDS=2, SAMPLES=160000 };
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
        .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(16000),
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

static void send_data(const void *data, size_t len)
{
    if (uart_write_bytes(UART_NUM_0, data, len) != len) abort();
}

static void capture(int16_t *pcm)
{
    init_mic();
    for (int pos=-3200; pos<SAMPLES; pos+=RX_CHUNK_FRAMES) {
        size_t got=0;
        ESP_ERROR_CHECK(i2s_channel_read(mic_rx, rx_words, sizeof(rx_words), &got, 200));
        ESP_ERROR_CHECK(got==sizeof(rx_words) ? ESP_OK : ESP_FAIL);
        if (pos<0) continue;
        if (!pos) send_data("START\n",6);
        for (int i=0; i<RX_CHUNK_FRAMES; ++i)
            pcm[pos+i]=(int16_t)(rx_words[2*i] >> 16);
        if ((pos+RX_CHUNK_FRAMES)%8000==0) {
            int peak=0;
            for(int i=pos+RX_CHUNK_FRAMES-8000;i<pos+RX_CHUNK_FRAMES;i++)
                if(abs(pcm[i])>peak) peak=abs(pcm[i]);
            char line[32];
            int n=snprintf(line,sizeof(line),"PEAK %d\n",peak);
            send_data(line,n);
        }
    }
    ESP_ERROR_CHECK(i2s_channel_disable(mic_rx));
    ESP_ERROR_CHECK(i2s_del_channel(mic_rx));
    uint32_t crc=esp_rom_crc32_le(0,(const uint8_t *)pcm,SAMPLES*2);
    send_data("PCM\n",4);
    send_data(pcm,SAMPLES*2);
    send_data(&crc,4);
}

void app_main(void)
{
    int16_t *pcm=heap_caps_malloc(SAMPLES*2,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);
    ESP_ERROR_CHECK(pcm ? ESP_OK : ESP_ERR_NO_MEM);
    ESP_ERROR_CHECK(uart_driver_install(UART_NUM_0,1024,0,0,NULL,0));
    ESP_ERROR_CHECK(uart_set_baudrate(UART_NUM_0,460800));
    for (;;) {
        uint8_t cmd;
        if (uart_read_bytes(UART_NUM_0,&cmd,1,pdMS_TO_TICKS(250))==1) {
            if (cmd=='?') send_data("MIC_READY\n",10);
            if (cmd=='R') capture(pcm);
        }
    }
}
