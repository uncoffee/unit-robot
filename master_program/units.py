from i2c import I2C_class
from tool_box import list_mage

class UnitsDict(dict):
    def _apply(self, action) -> None:
        for unit in self.values():
            action(unit)

    def reboot(self) -> None:
        self._apply(lambda unit: unit.reboot())

    def led(self,switch:bool):
        self._apply(lambda unit: unit.led(switch))

class units:
    NEET_ADD = 0x08
    COLLISION_CHECK = 0
    CHECK_BYTES = 4
    WHO = 1
    LED = 2
    REBOOT = 3

    def __init__(self, add:int=units.NEET_ADD):
        self.i2c = I2C_class(add)

    def collision_check(self) -> bool:
        list_mage(self.i2c.ask(COLLISION_CHECK,read_byte=CHECK_BYTES))
        bits = str(int(, 2))
        if bits.count("1") == len(bits) / 2:
            return True

        return False

    def who(self) -> int:
        return self.i2c.ask(WHO)

    def led(self,switch:bool) -> None:
        if (switch):
            self.ins.send(LED,1)
        else:
            self.ins.send(LED,0)

    def reboot(self) -> None:
        self.ins.send(REBOOT)

class rover(units):
    DIRECTION_GO  = 3 # 0b11
    DIRECTION_BACK = 0 # 0b00

    # ここちょっとわかりずらい。　1:前進 0:後退　前進するタイヤの反対側に進むから、直感と違う感じになってる。
    DIRECTION_RIGHT = 2 # 0b01
    DIRECTION_LEFT = 1 # 0b10

    # 命令の番号
    SET_TIME = 3
    CHANGE_DIRECTION = 4 
    SET_SPEED = 5
    HOW_SPEED = 6
    

    def __init__(self,slave_instance):
        super().__init__(slave_instance)

    def go(self,time:int) -> None:
        self.ins.send(rover.CHANGE_DIRECTION, rover.DIRECTION_GO)
        self.ins.send(rover.SET_TIME, time)

    def back(self,time:int) -> None:
        self.ins.send(rover.CHANGE_DIRECTION, rover.DIRECTION_BACK)
        self.ins.send(rover.SET_TIME, time)

    def right(self,time:int) -> None:
        self.ins.send(rover.CHANGE_DIRECTION, rover.DIRECTION_RIGHT)
        self.ins.send(rover.SET_TIME, time)

    def left(self,time:int) -> None:
        self.ins.send(rover.CHANGE_DIRECTION, rover.DIRECTION_LEFT)
        self.ins.send(rover.SET_TIME, time)

    def set_speed(self,speed:int) -> None:
        self.ins.send(rover.SET_SPEED,speed)

    def how_speed(self) -> int:
        return self.ins.ask(rover.HOW_SPEED)

    def stop(self) -> None:
        self.ins.send(rover.SET_TIME, 0)

class mist(units):
    SET_TIME = 3

    def __init__(self,slave_instance):
        super().__init__(slave_instance)

    def spray(self,time:int) -> None:
        self.ins.send(mist.SET_TIME, time)

    def stop(self) -> None:
        self.ins.send(mist.SET_TIME, 0)

class fan(units):
    SET_TIME = 3

    def __init__(self,slave_instance):
        super().__init__(slave_instance)

    def fan(self, time:int) -> None:
        self.ins.send(fan.SET_TIME, time)

    def stop(self) -> None:
        self.ins.send(fan.SET_TIME, 0)
    