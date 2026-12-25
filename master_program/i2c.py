from smbus2 import SMBus, i2c_msg
import time

class I2C_class:
    sleep = 0.1
    read_byte = 2
    master_id = 1
    retry = 5
    retry_sleep = 0.05

    def __init__(self, slave_id:int | None=None):
        self.slave_id = slave_id

    def send(self, fir:int, sec:int=0) -> bool:
        time.sleep(I2C_class.sleep)
        if not (0 <= fir <= 0xff) or not (0 <= sec <= 0xff):
            print(f"[Error] Failed to send to {self.slave_id}: 引数一つ目もしくは二つ目の値は0x00~0xff以内である必要があります")
            return False

        last_err = None
        for _ in range(I2C_class.retry):
            try:
                with SMBus(I2C_class.master_id) as bus:
                    bus.write_byte_data(self.slave_id, fir, sec)
                print(f"[Success] Sent to {self.slave_id}: '{fir}', '{sec}'")
                return True
            except Exception as e:
                last_err = e
                time.sleep(I2C_class.retry_sleep)

        print(f"[Error] Failed to send to {self.slave_id}: {last_err}")
        return False

    def read(self, byte:int | None=None) -> list[int] | None:
        if byte is None:
            byte = I2C_class.read_byte
        if byte > 32:
            print("受け取れるデータは`32`Byteが上限です") #多分これ無くても、ライブラリのエラーで落ちるけど。
            return None

        time.sleep(I2C_class.sleep)
        last_err = None
        for _ in range(I2C_class.retry):
            try:
                with SMBus(I2C_class.master_id) as bus:
                    msg = i2c_msg.read(self.slave_id, byte)
                    bus.i2c_rdwr(msg)
                    return list(msg)
            except Exception as e:
                last_err = e
                time.sleep(I2C_class.retry_sleep)

        print(f"[Error] Failed to read from {self.slave_id}: {last_err}")
        return None

    def ask(self, fir:int, sec:int=0, read_byte:int | None=None) -> list[int] | None:
        if not self.send(fir,sec):
            return None
        return self.read(read_byte)

def scan_i2c_bus(bus_number:int=1, retries:int=1, min_add=0x08, max_add=None) -> set[str]:
    if max_add == None:
        max_add = min_add + 1
        
    devices = set()
    # I2Cバスを開く
    with SMBus(bus_number) as bus:
        for _ in range(retries):
            # I2Cの通常アドレス範囲（0x08 〜 0x77）をスキャン
            for address in range(min_add, max_add):
                addr_str = f"0x{address:02x}"
                if addr_str in devices:
                    continue
                try:
                    # 空のデータを書き込んで応答があるか確認
                    bus.write_quick(address)
                    # 応答があれば、16進数の文字列にして追加
                    devices.add(addr_str)
                except OSError:
                    # 応答がない（機器が繋がっていない）場合はエラーになるのでスルー
                    pass
            time.sleep(0.05)
    return devices
