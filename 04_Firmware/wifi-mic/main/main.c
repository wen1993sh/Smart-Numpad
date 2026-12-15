#include <string.h>
#include "driver/i2s_std.h"
#include "driver/uart.h"
#include "esp_wifi.h"
#include "esp_random.h"
#include "esp_rom_crc.h"
#include "nvs_flash.h"
#include "lwip/sockets.h"
#include "mbedtls/gcm.h"

enum { PIN_BCLK=4, PIN_WS=5, PIN_DATA=6, RX_CHUNK_FRAMES=320, I2S_FRAME_WORDS=2 };
typedef struct { uint8_t ssid[32], pass[64], key[32]; } settings_t;
static settings_t cfg;
static esp_netif_t *netif;
static nvs_handle_t store;
static i2s_chan_handle_t mic_rx;
static int32_t rx_words[RX_CHUNK_FRAMES * I2S_FRAME_WORDS];

static void init_mic(void)
{
    i2s_chan_config_t channel = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_AUTO, I2S_ROLE_MASTER);
    channel.dma_desc_num = 18; // 360 ms of I2S buffering during Wi-Fi stalls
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

static void provision(void *unused)
{
    uint8_t c;
    for (;;) {
        if (uart_read_bytes(0,&c,1,pdMS_TO_TICKS(200))!=1) continue;
#ifdef NUMPAD_KEY_TEST
        if (c=='+' || c=='-' || c=='0') {
            extern void encoder_mode(int8_t);
            encoder_mode(c=='+' ? 1 : c=='-' ? -1 : 0);
            continue;
        }
#endif
        if (c=='?') {
            esp_netif_ip_info_t info={0};
            esp_netif_get_ip_info(netif,&info);
            printf("\nNPAD1 " IPSTR "\n",IP2STR(&info.ip));
        } else if (c=='!') {
            struct { settings_t data; uint32_t crc; } pkt;
            if (uart_read_bytes(0,&pkt,sizeof(pkt),pdMS_TO_TICKS(1500))!=sizeof(pkt)) continue;
            if (pkt.crc!=esp_rom_crc32_le(0,(uint8_t*)&pkt.data,sizeof(pkt.data))) continue;
            ESP_ERROR_CHECK(nvs_set_blob(store,"config",&pkt.data,sizeof(pkt.data)));
            ESP_ERROR_CHECK(nvs_commit(store));
            printf("\nSAVED\n");
            vTaskDelay(pdMS_TO_TICKS(250));
            esp_restart();
        }
    }
}

static void event(void *arg, esp_event_base_t base, int32_t id, void *data)
{
    if (base==WIFI_EVENT && (id==WIFI_EVENT_STA_START || id==WIFI_EVENT_STA_DISCONNECTED))
        esp_wifi_connect();
}

static bool write_all(int fd,const uint8_t *p,size_t len)
{
    while (len) {
        int n=send(fd,p,len,0);
        if (n<=0) return false;
        len-=n;
        p+=n;
    }
    return true;
}

// A fresh 96-bit challenge per connection. Use a distinct counter for each frame.
static void stream(int fd,mbedtls_gcm_context *g)
{
    uint8_t iv[16]={0}, request[20], cmd[4];
    esp_fill_random(iv,12);
    if (!write_all(fd,iv,12)) return;
    for (int pos=0;pos<sizeof(request);) {
        int n=recv(fd,request+pos,sizeof(request)-pos,0);
        if (n<=0) return;
        pos+=n;
    }
    if (mbedtls_gcm_auth_decrypt(g,4,iv,sizeof(iv),NULL,0,request+4,16,request,cmd)) return;
    if (!memcmp(cmd,"PING",4)) {
        write_all(fd,(uint8_t*)"OK",2);
        return;
    }
    const bool live = !memcmp(cmd,"LIVE",4);
    if (!live && memcmp(cmd,"MIC1",4)) return;
    static int16_t pcm[320];
    static uint8_t packet[656];
    init_mic();
    // End before the authenticated frame counter can wrap.
    const int limit = live ? INT32_MAX : 501;
    for (int frame=-9;frame<limit;frame++) {
        size_t got=0;
        if (i2s_channel_read(mic_rx,rx_words,sizeof(rx_words),&got,300)!=ESP_OK ||
            got!=sizeof(rx_words)) break;
        if (frame<=0) continue;
        for (int i=0;i<320;i++) pcm[i]=rx_words[2*i]>>16;
        uint32_t counter=htonl(frame);
        memcpy(iv+12,&counter,4);
        if (mbedtls_gcm_crypt_and_tag(g,MBEDTLS_GCM_ENCRYPT,sizeof(pcm),iv,sizeof(iv),
            NULL,0,(uint8_t*)pcm,packet,16,packet+sizeof(pcm))) break;
        if (!write_all(fd,packet,sizeof(packet))) break;
    }
    i2s_channel_disable(mic_rx);
    i2s_del_channel(mic_rx);
}

static void serve(void *unused)
{
    ESP_ERROR_CHECK(nvs_flash_init());
#ifdef NUMPAD_KEY_TEST
    extern void start_keyboard(void);
    start_keyboard();
#endif
    ESP_ERROR_CHECK(nvs_open("numpad",NVS_READWRITE,&store));
    ESP_ERROR_CHECK(esp_netif_init());
    ESP_ERROR_CHECK(esp_event_loop_create_default());
    netif=esp_netif_create_default_wifi_sta();
    ESP_ERROR_CHECK(uart_driver_install(0,1024,0,0,NULL,0));
    xTaskCreate(provision,"setup",4096,NULL,5,NULL);
    size_t len=sizeof(cfg);
    if (nvs_get_blob(store,"config",&cfg,&len)!=ESP_OK || len!=sizeof(cfg)) { vTaskDelete(NULL); return; }
    wifi_init_config_t init=WIFI_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_wifi_init(&init));
    ESP_ERROR_CHECK(esp_wifi_set_storage(WIFI_STORAGE_RAM));
    ESP_ERROR_CHECK(esp_event_handler_register(WIFI_EVENT,ESP_EVENT_ANY_ID,event,NULL));
    wifi_config_t wifi={0};
    memcpy(wifi.sta.ssid,cfg.ssid,32);
    memcpy(wifi.sta.password,cfg.pass,64);
    wifi.sta.threshold.authmode=WIFI_AUTH_WPA2_PSK;
    ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_STA));
    ESP_ERROR_CHECK(esp_wifi_set_config(WIFI_IF_STA,&wifi));
    ESP_ERROR_CHECK(esp_wifi_start());
#ifdef NUMPAD_KEY_TEST
    ESP_ERROR_CHECK(esp_wifi_set_ps(WIFI_PS_MIN_MODEM));
#else
    ESP_ERROR_CHECK(esp_wifi_set_ps(WIFI_PS_NONE));
#endif
    mbedtls_gcm_context g;
    mbedtls_gcm_init(&g);
    ESP_ERROR_CHECK(mbedtls_gcm_setkey(&g,MBEDTLS_CIPHER_ID_AES,cfg.key,256));
    int server=socket(AF_INET,SOCK_STREAM,0);
    struct sockaddr_in addr={.sin_family=AF_INET,.sin_port=htons(45871)};
    if (bind(server,(struct sockaddr*)&addr,sizeof(addr)) || listen(server,2)) abort();
    for (;;) {
        int fd=accept(server,NULL,NULL);
        if (fd<0) { vTaskDelay(pdMS_TO_TICKS(100)); continue; }
        struct timeval timeout={.tv_sec=2};
        int yes=1;
        setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&timeout,sizeof(timeout));
        setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&timeout,sizeof(timeout));
        setsockopt(fd,IPPROTO_TCP,TCP_NODELAY,&yes,sizeof(yes));
        stream(fd,&g);
        close(fd);
    }
}

void app_main(void) { xTaskCreate(serve,"wifi_mic",10240,NULL,5,NULL); }
