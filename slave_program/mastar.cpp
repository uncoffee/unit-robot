#include <Wire.h>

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
    
    void restart(uint32_t blank) {
        this->blank = blank;
        this->start = mil;
    }
};
uint32_t timer::mil = 0;

timer sleep = new timer(1000);

void setup() {
  Wire.begin(); // join I2C bus (address optional for master)
}

byte x = 0;

class mes {
  def mes(uint8_t target) {
    this->target = target;
  }

  def send(fir_b, sec_b) {
    Wire.beginTransmission(8); // transmit to device #8
    Wire.write(fir_b);              // sends one byte
    Wire.write(sec_b);              // sends one byte
    Wire.endTransmission();    // stop transmitting
  }
}
uint8_t num = ;

mes inst = new mes(num);

void loop() {
    timer::mil = millis();
    if (sleep.check()) {;
        inst.send(3,2);
    }
}
