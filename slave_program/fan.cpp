#include "default.hpp"
#include "led_checker"

namespace unit {
    constexpr uint8_t name = 0x04; // roverのID（仮）
    constexpr uint8_t add = 0x0b; // 重複しなければなんでもいい。

    constexpr uint8_t FAN_PIN = 12;
    timer run_timer = new timer(0);

    void set_time(uint8_t time) {
      run_timer.restart(time * 1000); // s -> ms
    }


    
    void fan_run() {
      if (run_timer.check()) {
        analogWrite(FAN_PIN, 0);
        led.off();
        return;
      }

      analogWrite(FAN_PIN, 255);
      led.red();
    }

    void setup() {
      pinMode(FAN_PIN, OUTPUT);
      new task("ファンを回す", set_time);
    }
}

void setup() {
    // 名前の変更とスレーブアドレスの設定は info() 関数を経由して行う　スレーブアドレスはI2Cのクラスで設定しろよ？うるせええ default_programは半神のクラスなんだよ！
    default_program::info(unit::name, unit::add);
    
    // セットアップ実行
    default_program::setup();
    unit::setup();
    task::show();
}

timer pro_clock = new timer(20);

void loop() {
    // タイマー用変数の更新
    timer::mil = millis();

    if (sleep.rcheck()) {
        i2c::run_program();
        unit::fan_run();
    }
}