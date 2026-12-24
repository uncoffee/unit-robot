#include "default.hpp"

namespace unit {
    constexpr uint8_t job_id = 0x04; // roverのID（仮）

    constexpr uint8_t FAN_PIN = 12;
    timer run_timer(0);

    void set_time(uint8_t time) {
      run_timer.restart((uint32_t)time * 1000UL); // s -> ms
    }
    
    void fan_run() {
      if (run_timer.check()) {
        analogWrite(FAN_PIN, 0);
        return;
      }

      analogWrite(FAN_PIN, 255);
    }

    void setup() {
      pinMode(FAN_PIN, OUTPUT);
      new task("ファンを回す", set_time);
    }
}

void setup() {
    // セットアップ実行
    default_program::setup(unit::job_id);
    unit::setup();
    task::show();
}

timer run_timer(20);

void loop() {
    // タイマー用変数の更新
    timer::mil = millis();

    if (run_timer.rcheck()) {
        i2c::run_program();
        unit::fan_run();
    }
}