#include "default.hpp"

namespace unit {
    constexpr uint8_t name = 0x01; // roverのID（仮）
    constexpr uint8_t add = 0x08; // 重複しなければなんでもいい。
    
    // ピン配置の定義
    constexpr int FRONT_R = 11; // 前進のPIN1
    constexpr int BACK_R = 12; // 後退のPIN1
  
    constexpr int FRONT_L = 9; // 前進のPIN2
    constexpr int BACK_L = 10; // 後退のPIN2
    bool right = true;
    bool left = true;
    uint8_t duty = 255; // 255の値が100%
    timer run_timer = new timer(0);
    

    void set_time(uint8_t time) {
      run_timer.restart(time * 1000); // s -> ms
    }
  
    void change_direction(uint8_t bool_num) {
      if(bool_num == 0) {
        right = false;
        left = false;
        
      } else if (bool_num == 1) {
        right = true;
        left = false;
        
      } else if (bool_num == 2) {
        right = false;
        left = true;
        
      } else if (bool_num == 3) {
        right = true;
        left = true;
      }
    }

    void set_speed(uint8_t speed) {
      duty = speed;
    }

    void how_speed(uint8_t _) {
      i2c::result_set(duty);
    }

    void setup() {
      pinMode(FRONT_R, OUTPUT);
      pinMode(BACK_R, OUTPUT);
      pinMode(FRONT_L, OUTPUT);
      pinMode(BACK_L, OUTPUT);
      
      new task("roverの稼働時間を設定。",set_time);
      new task("進行方向を設定。引数は 0b Left Right。",change_direction);
      new task("速度設定。0~255で指定",set_speed);
      new task("現在の速度を返信",how_speed);
    }
  
    void _rover_stop() {
      analogWrite(FRONT_R, 0);
      analogWrite(BACK_R, 0);
      analogWrite(FRONT_L, 0);
      analogWrite(BACK_L, 0);
    }

    void rover_run() {
      if (run_timer.check()) {
        _rover_stop();
        return;
      }
    
      if (right) {
        analogWrite(FRONT_R, duty);
        analogWrite(BACK_R, 0);
      } else {
        analogWrite(BACK_R, duty);
        analogWrite(FRONT_R, 0);
      }
    
      if (left) {
        analogWrite(FRONT_L, duty);
        analogWrite(BACK_L, 0);
      } else {
        analogWrite(BACK_L, duty);
        analogWrite(FRONT_L, 0);
      }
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

timer sleep_modoki = new timer(20);

void loop() {
    // タイマー用変数の更新
    timer::mil = millis();

    if (sleep_modoki.rcheck()) {
        i2c::run_program();
        unit::rover_run();
    }
}