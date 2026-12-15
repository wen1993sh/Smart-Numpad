idf_component_register(SRCS "../../wifi-mic/main/main.c" "key.c"
    PRIV_REQUIRES esp_driver_i2s esp_driver_uart esp_driver_gpio esp_wifi esp_event esp_netif
                  nvs_flash lwip mbedtls esp_hw_support esp_hid bt)
target_compile_definitions(${COMPONENT_LIB} PRIVATE NUMPAD_KEY_TEST=1)
