from pathlib import Path
from i2c import I2C_class, scan_i2c_bus
from tool_box import list_mage, json_to_dict
import time

class UnitsDict(dict):
    INIT_ADD = 0x08
    MIN_ADD = 0x09
    MAX_ADD = 0x18
    UNITSLAVE_ID_SIZE = set(range(MIN_ADD, MAX_ADD))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.last_run_time = 0.0

    def _apply(self, action) -> None:
        for unit in self.values():
            action(unit)

    def _register_unit(self, job_name: str, unit_inst) -> str:
        key_num = 1
        new_name = job_name
        while new_name in self:
            new_name = f"{job_name}({key_num})"
            key_num += 1
        self[new_name] = unit_inst
        return new_name

    def update(self, min_interval: float = 1.0) -> "UnitsDict":
        time_now = time.time()
        if time_now - self.last_run_time < min_interval:
            print("再実行まで一秒以上間隔を空けて実行してください")
            return self

        self.last_run_time = time_now
        scanned = scan_i2c_bus(min_add=self.INIT_ADD, max_add=self.MAX_ADD)
        slaves_address = {int(addr, 16) for addr in scanned}
        registered_adds = {unit.i2c.slave_id for unit in self.values()}

        # すでにアドレス割り当て済みの未登録スレーブを検出して登録
        for addr in sorted(slaves_address & self.UNITSLAVE_ID_SIZE):
            if addr in registered_adds:
                continue

            job_id = units(addr)._who()
            job_name = id_to_name(job_id)
            class_object = CLASS_DICT.get(job_name)
            if not class_object:
                print(f"辞書に登録されていないユニットを検出しました (addr=0x{addr:02x}, job_id={job_id})")
                continue

            self._register_unit(job_name, class_object(addr))
            registered_adds.add(addr)

        # 初期アドレス(0x08)にある新規スレーブに空きアドレスを割り当てて登録
        free_address = sorted(self.UNITSLAVE_ID_SIZE - slaves_address)
        if self.INIT_ADD in slaves_address and free_address:
            if UNKNOWN_INST._collision_check():
                job_id = UNKNOWN_INST._who()
                job_name = id_to_name(job_id)
                class_object = CLASS_DICT.get(job_name)
                if not class_object:
                    print(f"辞書に登録されていないユニットを登録しようとしています (job_id={job_id})")
                    return self

                new_add = free_address[0]
                if UNKNOWN_INST._change_id(new_add):
                    self._register_unit(job_name, class_object(new_add))

            else:
                print("二機以上接続されています")
        return self

    def reboot(self) -> None:
        self._apply(lambda unit: unit.reboot())

    def led(self,switch:bool):
        self._apply(lambda unit: unit.led(switch))

    def open(self, *args, **keywords):
        pass

    def close(self) -> None:
        self.reboot()

class units:
    COLLISION_CHECK = 0
    CHECK_BYTES = 4
    WHO = 1
    CHANGE_ID = 2
    LED = 3
    REBOOT = 4

    def __init__(self, add):
        self.i2c = I2C_class(add)

    def _collision_check(self, checks:int=2) -> bool:
        first_data = None
        for _ in range(checks):
            data = self.i2c.ask(units.COLLISION_CHECK, read_byte=units.CHECK_BYTES)
            if not data:
                return False
            bits = list_mage(data)
            print(f"1の個数：{bits.count('1')}, 全体の長さ：{len(bits)}")
            if bits.count("1") != len(bits) / 2:
                return False
            if first_data is None:
                first_data = data
            elif data != first_data:
                return False
        return True

    def _who(self) -> int | None:
        data = self.i2c.ask(units.WHO, read_byte=1)
        if not data:
            return None
        return data[0]

    def _change_id(self, new_add:int) -> bool:
        return self.i2c.send(units.CHANGE_ID, new_add)

    def led(self,switch:bool) -> None:
        if (switch):
            self.i2c.send(units.LED,1)
        else:
            self.i2c.send(units.LED,0)

    def open(self) -> None:
        pass

    def reboot(self) -> None:
        self.i2c.send(units.REBOOT)


class rover(units):
    DIRECTION_GO  = 3 # 0b11
    DIRECTION_BACK = 0 # 0b00

    # ここちょっとわかりずらい。　1:前進 0:後退　前進するタイヤの反対側に進むから、直感と違う感じになってる。
    DIRECTION_RIGHT = 2 # 0b01
    DIRECTION_LEFT = 1 # 0b10

    # 命令の番号
    SET_TIME = 5
    CHANGE_DIRECTION = 6
    SET_SPEED = 7
    HOW_SPEED = 8
    

    def __init__(self,slave_instance):
        super().__init__(slave_instance)

    def go(self,time:int) -> None:
        self.i2c.send(rover.CHANGE_DIRECTION, rover.DIRECTION_GO)
        self.i2c.send(rover.SET_TIME, time)

    def back(self,time:int) -> None:
        self.i2c.send(rover.CHANGE_DIRECTION, rover.DIRECTION_BACK)
        self.i2c.send(rover.SET_TIME, time)

    def right(self,time:int) -> None:
        self.i2c.send(rover.CHANGE_DIRECTION, rover.DIRECTION_RIGHT)
        self.i2c.send(rover.SET_TIME, time)

    def left(self,time:int) -> None:
        self.i2c.send(rover.CHANGE_DIRECTION, rover.DIRECTION_LEFT)
        self.i2c.send(rover.SET_TIME, time)

    def set_speed(self,speed:int) -> None:
        self.i2c.send(rover.SET_SPEED,speed)

    def how_speed(self) -> int | None:
        data = self.i2c.ask(rover.HOW_SPEED, read_byte=1)
        if not data:
            return None
        return data[0]

    def stop(self) -> None:
        self.i2c.send(rover.SET_TIME, 0)

class mist(units):
    SET_TIME = 5

    def __init__(self,slave_instance):
        super().__init__(slave_instance)

    def spray(self,time:int) -> None:
        self.i2c.send(mist.SET_TIME, time)

    def stop(self) -> None:
        self.i2c.send(mist.SET_TIME, 0)

class fan(units):
    SET_TIME = 5

    def __init__(self,slave_instance):
        super().__init__(slave_instance)

    def fan(self, time:int) -> None:
        self.i2c.send(fan.SET_TIME, time)

    def stop(self) -> None:
        self.i2c.send(fan.SET_TIME, 0)

UNITJOB_FILE = Path(__file__).resolve().parent / "UnitJobID.json"
job_id_dict = json_to_dict(UNITJOB_FILE)
def id_to_name(num:int | str | None) -> str | None:
    if num is None or job_id_dict is None:
        return None
    if type(num) == int:
        num = str(num)
    unit_name = job_id_dict.get(num)
    return unit_name

INIT_ADD = UnitsDict.INIT_ADD
UNKNOWN_INST = units(INIT_ADD) # 8番は最初の接続時に使うアドレス
CLASS_DICT = {
    "rover":rover,
    "mist":mist,
    "fan":fan
}

def setup() -> UnitsDict:
    return UnitsDict()

if __name__ == "__main__":
    uni_dic = setup()
    try:
        while True:
            time.sleep(1)
            uni_dic.update()
            print(uni_dic)

    except:
        pass

    finally:
        uni_dic.close()

