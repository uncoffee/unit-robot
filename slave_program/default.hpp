#ifndef DEFAULT_HPP
#define DEFAULT_HPP

#include <Arduino.h>
#include <Wire.h>
#include <avr/wdt.h>

class task {
private:
    void (*func)(uint8_t);
    const char* name;
    static constexpr int8_t MAX_TASK = 10;
    static task* inst_list[MAX_TASK];
    static uint8_t _count;

public:
    task(const char* name, void (*func)(uint8_t)) : name(name), func(func) {
        if (_count < MAX_TASK) {
            inst_list[_count] = this;
            _count++;
        }
    }

    static void search(uint8_t job_num, uint8_t value) {
        if (job_num < _count && inst_list[job_num] != nullptr) {
            inst_list[job_num]->func(value);
        }
    }

    static void show() {
        Serial.println("オーダー番号|役割");
        for (uint8_t i = 0; i < _count; i++) {
            Serial.print(i);
            Serial.print("番\t");
            Serial.println(inst_list[i]->name);
        }
    }
};
uint8_t task::_count = 0;
task* task::inst_list[task::MAX_TASK];

class timer {
private:
    uint32_t blank = 0;
    uint32_t start = 0;

public:
    static uint32_t mil;

    timer(uint32_t blank=0) {
        this->blank = blank;
        this->start = mil;
    }

    bool check() {
        if (mil - this->start >= this->blank) {
            return true;
        } else {
            return false;
        }
    }

    bool rcheck() {
      if(check()) {
        restart(this->blank);
        return true;
      } else {
        return false;
      }
    }

    void restart(uint32_t blank) {
        this->blank = blank;
        this->start = mil;
    }
};
uint32_t timer::mil = 0;

namespace i2c {
    volatile uint8_t job_id;
    volatile uint8_t set_value;

    const uint8_t* volatile listp = nullptr;
    volatile uint8_t list_length = 0;

    uint8_t onelist[1];
    
    volatile bool i2c_flag = false;
    
    // 受信処理
    void receiveEvent(int howMany) {
        if (howMany < 1) {
            return;
        }
        job_id = Wire.read();
        
        if (howMany > 1) {
            set_value = Wire.read();
        } else {
            set_value = 0;
        }

        while (Wire.available()) {
            char _ = Wire.read();
        }
        i2c_flag = true;
    }

    // 送信処理
    void requestEvent() {
        const uint8_t* ptr = listp;
        if (ptr == nullptr || list_length == 0) {
            return;
        }

        Wire.write(ptr, list_length);
        listp = nullptr;
        list_length = 0;
    }

    void send(const uint8_t* data, uint8_t len) {
        noInterrupts();
        listp = data;
        list_length = len;
        interrupts();
    }

    void send_one(uint8_t data) {
        noInterrupts();
        onelist[0] = data;
        listp = onelist;
        list_length = 1;
        interrupts();
    }

    void run_program() {
        if (i2c_flag) {
            noInterrupts();
            uint8_t id = job_id;
            uint8_t val = set_value;
            i2c_flag = false;
            interrupts();
            task::search(id, val);
        }
    }
}



namespace default_program {
    constexpr uint8_t LED_PIN = 13;
    uint8_t my_job_id = 0;
    uint8_t slave_address = 0x08;

    constexpr uint8_t unique_length = 4;
    uint8_t unique_address[unique_length];

    void make_unique_add() {
        // 0〜31の配列を用意（固定長なのでメモリ安全）
        uint8_t indices[32];
        for (uint8_t i = 0; i < 32; i++) {
            indices[i] = i;
        }
        uint32_t result = 0;

        // 16回だけランダムに選んで、選ばれた場所と後ろの要素を入れ替える
        // （32回全部シャッフルする必要がないためさらに高速）
        for (uint8_t i = 0; i < 16; i++) {
            // i 〜 31 の範囲からランダムにインデックスを選ぶ
            uint8_t j = random(i, 32);

            // 選んだビット位置を取り出す
            uint8_t bit_pos = indices[j];

            // 選ばれた要素を先頭側(i)と入れ替えて、次からは選ばれないようにする
            indices[j] = indices[i];
            indices[i] = bit_pos;

            // 該当ビットを1にする（1UL = unsigned long 32ビットの1）
            result |= (1UL << bit_pos);
        }

        unique_address[0] = result & 0xFF;
        unique_address[1] = (result >> 8) & 0xFF;
        unique_address[2] = (result >> 16) & 0xFF;
        unique_address[3] = (result >> 24) & 0xFF;
    }

    void unique_add(uint8_t _ = 0) {
        i2c::send(unique_address, unique_length);
    }
    
    void job_id(uint8_t _ = 0) {
        i2c::send_one(my_job_id);
    }

    void change_id(uint8_t address) {
        Wire.end();
        slave_address = address;
        Wire.begin(slave_address);
        Wire.onReceive(i2c::receiveEvent);
        Wire.onRequest(i2c::requestEvent);
    }
    
    void reboot(uint8_t _ = 0) {
        wdt_enable(WDTO_15MS);
        while (1) {}
    }
    
    void led(uint8_t flag) {
        digitalWrite(LED_PIN, flag);
    }
  
    void setup(uint8_t job) {
        Wire.begin(slave_address);
        Wire.onReceive(i2c::receiveEvent);
        Wire.onRequest(i2c::requestEvent);
        Serial.begin(9600);
        my_job_id = job;
        
        MCUSR = 0;
        wdt_disable();

        pinMode(LED_PIN, OUTPUT);

        randomSeed(analogRead(A0));
        make_unique_add();
        
        new task("コリジョン検知に固有アドレスの送信", unique_add);
        new task("自分の役職を送信", job_id);
        new task("スレーブアドレスの変更", change_id);
        new task("基板上のLEDの点灯を制御", led);
        new task("再起動させる", reboot);
    }
}


#endif