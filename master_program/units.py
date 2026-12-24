from pathlib import Path
from i2c import I2C_class, scan_i2c_bus
from tool_box import list_mage, json_to_dict

class UnitsDict(dict):
    def _apply(self, action) -> None:
        for unit in self.values():
            action(unit)

    def reboot(self) -> None:
        self._apply(lambda unit: unit.reboot())

    def led(self,switch:bool):
        self._apply(lambda unit: unit.led(switch))

    def open(self, *args, **keywords):
        self._apply(lambda unit: unit.open(*args, **keywords))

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

    def _collision_check(self) -> bool:
        data = self.i2c.ask(units.COLLISION_CHECK, read_byte=units.CHECK_BYTES)
        if not data:
            return False
        bits = list_mage(data)
        if bits.count("1") == len(bits) / 2:
            return True

        return False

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
def id_to_name(num:int | str) -> str:
    if type(num) == int:
        num = str(num)
    unit_name = job_id_dict.get(num)
    return unit_name

UNKNOWN_INST = units(8) #8番は最初の接続時に使うアドレス
CLASS_DICT = {
    "rover":rover,
    "mist":mist,
    "fan":fan
}
UNITS_DICT = UnitsDict()
slaves_address = set()
MIN_ADD = 0x09
MAX_ADD = 0x18
UNITSLAVE_ID_SIZE = {str(i) for i in range(MIN_ADD, MAX_ADD)}
def setup(units_dict:UnitsDict=UNITS_DICT):
    slaves_address = scan_i2c_bus(min_add=MIN_ADD, max_add=MAX_ADD)
    free_address = sorted(UNITSLAVE_ID_SIZE - slaves_address)
    if slaves_address in 0x08 and free_address != set():
        if UNKNOWN_INST._collision_check():
            job_name = id_to_name(UNKNOWN_INST._who())
            class_object = CLASS_DICT.get(job_name)
            if not class_object:
                print("辞書に登録されていないユニットを登録しようとしています")
            units_dict[job_name] = class_object(int(free_address[0]))
    return units_dict