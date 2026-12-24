#include "default.hpp"
#include <Adafruit_BME280.h>

"
////////////////////////////////////////////////////////////////////////////

このプログラムは使用していません。
現在は温湿度センサをファームウェアで中継せずに直接マイコンから通信する設計になっています。

////////////////////////////////////////////////////////////////////////////
"
namespace unit {
    constexpr uint8_t name = 0x03; // roverのID（仮）
    constexpr uint8_t add = 0x0a; // 重複しなければなんでもいい。

    uint8_t BME_ID = 0x76; // 初期値として0x76に設定
    float raw_temp; // ℃
    float raw_hum; // %
    float raw_pres; // hPa

    uint16_t temp;
    uint16_t hum;
    uint16_t pres;

    void BME_get() {
      raw_temp = bme.readTemperature(); // 温度
      raw_hum = bme.readHumidity(); // 湿度
      raw_pres = bme.readPressure(); // 気圧
    }

    void calculat() {
      temp = (uint16_t)(raw_temp * 1000 + 0.5);
      hum = (uint16_t)(raw_hum * 1000 + 0.5);
      pres = (uint16_t)(raw_pres * 1000 + 0.5);
    }

    bool _BME() {
      if (bme.begin(BME_ID)) {
        return true;
      }
      BME_ID = 0x77

      if (bme.begin(BME_ID)) {
        return true;
      }

      Serial.println("温湿度センサーが見つかりません")
      return false;
    }

    void data_receive(uint8_t _=0) {
      calculat();
      uint8_t observe_datas[4];
      observe_datas
      i2c::result_set(temp, pres);
    }
    
    void setup() {
      _BME();

      new task("気象データを返す",data_receive);
    }
};

void setup() {
    // 名前の変更とスレーブアドレスの設定は info() 関数を経由して行う　スレーブアドレスはI2Cのクラスで設定しろよ？うるせええ default_programは半神のクラスなんだよ！
    default_program::info(unit::name, unit::add);
    
    // セットアップ実行
    default_program::setup();
    unit::setup();
    task::show();
}

timer run_timer(20);
timer get_data(200);

void loop() {
    // タイマー用変数の更新
    timer::mil = millis();

    if (run_timer.rcheck()) {
        i2c::run_program();
    }

    if (get_data.rcheck()) {
        unit::BME_get();
        unit::calculat();
    }
}