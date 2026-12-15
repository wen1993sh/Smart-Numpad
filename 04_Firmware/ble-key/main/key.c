#include <stdatomic.h>
#include <string.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#include "esp_bt.h"
#include "esp_bt_main.h"
#include "esp_gap_ble_api.h"
#include "esp_gatts_api.h"
#include "esp_hidd.h"
#include "esp_log.h"
#include "nvs.h"
#include "freertos/queue.h"

#define NAME "Smart Numpad"
static esp_hidd_dev_t *device;
static atomic_bool connected, authenticated, configured, started;
static atomic_uint generation;
static const uint8_t keyboard[] = {
    0x05,0x01,0x09,0x06,0xa1,0x01,0x85,0x01,
    0x05,0x07,0x19,0xe0,0x29,0xe7,0x15,0,0x25,1,
    0x75,1,0x95,8,0x81,2,0x95,1,0x75,8,0x81,1,
    0x95,5,0x75,1,0x05,8,0x19,1,0x29,5,0x91,2,
    0x95,1,0x75,3,0x91,1,
    0x95,6,0x75,8,0x15,0,0x25,0x65,0x05,7,
    0x19,0,0x29,0x65,0x81,0,0xc0,
    // Consumer Control, report 2: volume up, down, mute, padding
    0x05,0x0c,0x09,0x01,0xa1,0x01,0x85,0x02,
    0x15,0,0x25,1,0x09,0xe9,0x09,0xea,0x09,0xe2,
    0x75,1,0x95,3,0x81,2,0x75,5,0x95,1,0x81,1,0xc0
};
static esp_hid_raw_report_map_t maps[] = {{.data=keyboard,.len=sizeof(keyboard)}};
static esp_hid_device_config_t config = {
    .device_name=NAME,.manufacturer_name="Numpad",.serial_number="S3-01",
    .product_id=1,.version=0x0100,.report_maps=maps,.report_maps_len=1
};
static esp_ble_adv_params_t adv={
    .adv_int_min=0x40,.adv_int_max=0x80,.adv_type=ADV_TYPE_IND,
    .own_addr_type=BLE_ADDR_TYPE_PUBLIC,.channel_map=ADV_CHNL_ALL,
    .adv_filter_policy=ADV_FILTER_ALLOW_SCAN_ANY_CON_ANY
};
static uint8_t payload[]={2,1,6, 3,3,0x12,0x18, 3,0x19,0xc1,0x03,
    13,9,'S','m','a','r','t',' ','N','u','m','p','a','d'};
static void advertise(void)
{
    if (started && configured && !connected)
        ESP_ERROR_CHECK_WITHOUT_ABORT(esp_ble_gap_start_advertising(&adv));
}
static void gap(esp_gap_ble_cb_event_t event,esp_ble_gap_cb_param_t *p)
{
    switch(event) {
    case ESP_GAP_BLE_ADV_DATA_RAW_SET_COMPLETE_EVT:
        configured=p->adv_data_raw_cmpl.status==ESP_BT_STATUS_SUCCESS;
        advertise();
        break;
    case ESP_GAP_BLE_ADV_START_COMPLETE_EVT:
        ESP_LOGI("KEY","ADV status=%d",p->adv_start_cmpl.status);
        break;
    case ESP_GAP_BLE_SEC_REQ_EVT:
        esp_ble_gap_security_rsp(p->ble_security.ble_req.bd_addr,true);
        break;
    case ESP_GAP_BLE_AUTH_CMPL_EVT:
        authenticated=p->ble_security.auth_cmpl.success;
        ESP_LOGI("KEY","AUTH %d",authenticated);
        break;
    default: break;
    }
}
static void hid(void *arg,esp_event_base_t base,int32_t id,void *data)
{
    if (id==ESP_HIDD_START_EVENT) {
        started=true;
        advertise();
    } else if (id==ESP_HIDD_CONNECT_EVENT) {
        connected=true;
        ESP_LOGI("KEY","connected");
    } else if (id==ESP_HIDD_DISCONNECT_EVENT) {
        connected=false;
        authenticated=false;
        generation++;
        advertise();
    }
}

static const gpio_num_t pins[] = {GPIO_NUM_7, GPIO_NUM_8, GPIO_NUM_9};
static const uint8_t usages[] = {0x59, 0x5a, 0x57}; // keypad 1, 2, +
enum { KEY_COUNT = sizeof(pins)/sizeof(pins[0]) };
_Static_assert(KEY_COUNT == sizeof(usages) && KEY_COUNT <= 6, "HID key map");

static void scan(void *unused)
{
    unsigned changes[KEY_COUNT]={0}, presses[KEY_COUNT]={0}, releases[KEY_COUNT]={0};
    unsigned epoch=generation, active=0, retry=0;
    int stable[KEY_COUNT];
    bool dirty=false;
    for (int i=0;i<KEY_COUNT;i++) {
        stable[i]=gpio_get_level(pins[i]);
        ESP_LOGI("KEY","G%d initial=%d",pins[i],stable[i]);
    }
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(2));
        // A held switch must be released and pressed again after reconnection.
        if (epoch!=generation || !connected || !authenticated) {
            epoch=generation;
            active=0;
            dirty=false;
            retry=0;
        }
        for (int i=0;i<KEY_COUNT;i++) {
            int level=gpio_get_level(pins[i]);
            if (level==stable[i]) { changes[i]=0; continue; }
            if (++changes[i]<6) continue;
            stable[i]=level;
            changes[i]=0;
            if (!level) presses[i]++; else releases[i]++;
            ESP_LOGI("KEY","G%d %s down=%u up=%u",pins[i],level?"UP":"DOWN",presses[i],releases[i]);
            if (!connected || !authenticated || epoch!=generation) continue;
            if (!level) active|=1u<<i; else active&=~(1u<<i);
            dirty=true;
            retry=0;
        }
        if (!dirty) continue;
        if (retry) { retry--; continue; }
        uint8_t report[8]={0};
        int slot=2;
        for (int i=0;i<KEY_COUNT;i++) {
            if (active & (1u<<i)) report[slot++]=usages[i];
        }
        esp_err_t err=esp_hidd_dev_input_set(device,0,1,report,sizeof(report));
        dirty=err!=ESP_OK;
        if (dirty) retry=10;
    }
}
#define ENC_X GPIO_NUM_13
#define ENC_Y GPIO_NUM_14
static atomic_int polarity;
static QueueHandle_t volume_queue;
typedef struct { unsigned epoch; uint8_t value; } volume_event_t;

// UART calibration: 0 disables output, +/- selects clockwise polarity.
void encoder_mode(int8_t direction)
{
    nvs_handle_t handle;
    if (nvs_open("encoder",NVS_READWRITE,&handle)!=ESP_OK) return;
    if (nvs_set_i8(handle,"sign",direction)==ESP_OK && nvs_commit(handle)==ESP_OK)
        polarity=direction;
    nvs_close(handle);
    ESP_LOGI("DIAL","mode=%d",polarity);
}

static int read_dial(void)
{
    return gpio_get_level(ENC_X)*2+gpio_get_level(ENC_Y);
}

static void dial_scan(void *unused)
{
    static const int8_t delta[16]={0,1,-1,0, -1,0,0,1, 1,0,0,-1, 0,-1,1,0};
    int prev=read_dial(), candidate=prev, sum=0, position=0;
    ESP_LOGI("DIAL","initial=%d mode=%d",prev,polarity);
    TickType_t tick=xTaskGetTickCount();
    for (;;) {
        vTaskDelayUntil(&tick,pdMS_TO_TICKS(1));
        int state=read_dial();
        if (candidate!=state) {candidate=state; continue;}
        if (state==prev) continue;
        int step=delta[4*prev+state];
        prev=state;
        if (!step) {sum=0; ESP_LOGW("DIAL","skipped state"); continue;}
        sum+=step;
        if (sum!=2 && sum!=-2) continue;
        sum=0;
        position+=step;
        int sign=polarity;
        ESP_LOGI("DIAL","step=%d pos=%d mode=%d",step,position,sign);
        if (!sign || !connected || !authenticated) continue;
        volume_event_t e={.epoch=generation,.value=step*sign>0 ? 1 : 2};
        if (!xQueueSend(volume_queue,&e,0)) ESP_LOGW("DIAL","queue full");
    }
}

static void volume_sender(void *unused)
{
    volume_event_t e;
    while (xQueueReceive(volume_queue,&e,portMAX_DELAY)) {
        if (!connected || !authenticated || !polarity || e.epoch!=generation) continue;
        esp_err_t err=esp_hidd_dev_input_set(device,0,2,&e.value,1);
        if (err!=ESP_OK) {ESP_LOGW("DIAL","send=%d",err); continue;}
        uint8_t release=0;
        vTaskDelay(pdMS_TO_TICKS(18));
        while (connected && e.epoch==generation &&
               esp_hidd_dev_input_set(device,0,2,&release,1)!=ESP_OK)
            vTaskDelay(pdMS_TO_TICKS(10));
        vTaskDelay(pdMS_TO_TICKS(12));
    }
}

static void start_dial(void)
{
    nvs_handle_t h;
    int8_t sign=0;
    if (nvs_open("encoder",NVS_READONLY,&h)==ESP_OK) {
        if (nvs_get_i8(h,"sign",&sign)==ESP_OK && (sign==1 || sign==-1)) polarity=sign;
        nvs_close(h);
    }
    volume_queue=xQueueCreate(6,sizeof(volume_event_t));
    configASSERT(volume_queue);
    xTaskCreate(volume_sender,"volume",4096,NULL,5,NULL);
    xTaskCreate(dial_scan,"dial",3072,NULL,6,NULL);
}
void start_keyboard(void)
{
    gpio_config_t pin={.pin_bit_mask=(1ULL<<ENC_X)|(1ULL<<ENC_Y),.mode=GPIO_MODE_INPUT,
                       .pull_up_en=GPIO_PULLUP_ENABLE};
    for (int i=0;i<KEY_COUNT;i++) pin.pin_bit_mask|=1ULL<<pins[i];
    ESP_ERROR_CHECK(gpio_config(&pin));
    esp_bt_controller_config_t c=BT_CONTROLLER_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_bt_controller_init(&c));
    ESP_ERROR_CHECK(esp_bt_controller_enable(ESP_BT_MODE_BLE));
    ESP_ERROR_CHECK(esp_bluedroid_init());
    ESP_ERROR_CHECK(esp_bluedroid_enable());
    ESP_ERROR_CHECK(esp_ble_gap_register_callback(gap));
    ESP_ERROR_CHECK(esp_ble_gatts_register_callback(esp_hidd_gatts_event_handler));
    uint8_t auth=ESP_LE_AUTH_REQ_SC_BOND,io=ESP_IO_CAP_NONE;
    ESP_ERROR_CHECK(esp_ble_gap_set_security_param(ESP_BLE_SM_AUTHEN_REQ_MODE,&auth,1));
    ESP_ERROR_CHECK(esp_ble_gap_set_security_param(ESP_BLE_SM_IOCAP_MODE,&io,1));
    ESP_ERROR_CHECK(esp_ble_gap_set_device_name(NAME));
    ESP_ERROR_CHECK(esp_ble_gap_config_adv_data_raw(payload,sizeof(payload)));
    ESP_ERROR_CHECK(esp_hidd_dev_init(&config,ESP_HID_TRANSPORT_BLE,hid,&device));
    start_dial();
    xTaskCreate(scan,"key_scan",4096,NULL,5,NULL);
}
