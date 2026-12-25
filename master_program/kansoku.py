from bmp280 import BMP280
from i2c import scan_i2c_bus

class thsensor:
    def __init__(self):
        self.lock = False
        self.slave_id = 0x76

    def getdata(self):
        if (self.lock):
            temp = self.bmp280.get_temperature()
            pres = self.bmp280.get_pressure()
            return {"temp":temp, "pres":pres}

        return {"temp":0, "pres":0}

    def open(self):
        slaves = scan_i2c_bus(self.slave_id)
        if slaves:
            self.lock = True

    def close(self):
        pass

def setup() -> thsensor:
    return thsensor()