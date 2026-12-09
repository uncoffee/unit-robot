from bmp280 import BMP280
from smbus2 import SMBus

class thsensor:
    def getdata(self, printer):
        printer("温湿度センサーの値を取ります")
        temp = self.bmp280.get_temperature()
        pres = self.bmp280.get_pressure()
        return {"temp":temp, "pres":pres}

if __name__ == "__main__":
    a = kansoku()
    a.getdata()

    check()