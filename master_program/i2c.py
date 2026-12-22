from smbus2 import SMBus, i2c_msg
import time

class I2C_class:
    sleep = 0.1
    write_byte = 2
    read_byte = 2
    master_id = 1
    retry = 5
    retry_sleep = 0.05

    def __init__(self, slave_id:int | None=None):
        self.slave_id = slave_id

    def send(self, send_bytes:list) -> bool:
        time.sleep(I2C_class.sleep)
        if len(send_bytes) == 0:
            raise ValueError("何も入力されていません")

        elif len(send_bytes) > I2C_class.write_byte:
            raise ValueError("入力データが規定を超過しています")

        for _ in range(len(send_bytes) - I2C_class.write_byte):
            send_bytes.append(0)

        fir = send_bytes[0]
        sec = send_bytes[1]
        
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

    def read(self, byte=I2C_class.read_byte) -> list | None:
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

    def ask(self, write:list, read:int=I2C_class.read_byte) -> list | None:
        if not self.send(write):
            return None
        return self.read(byte=read)

def scan_i2c_bus(bus_number=1, retries=3):
    devices = set()
    # I2Cバスを開く
    with SMBus(bus_number) as bus:
        for _ in range(retries):
            # I2Cの通常アドレス範囲（0x08 〜 0x77）をスキャン
            for address in range(0x08, 0x78):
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
    return sorted(devices)
