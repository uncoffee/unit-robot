from i2c import I2C_class, scan_i2c_bus
from tool_box import create_instance, custom_print, id_to_name
from units import UnitsDict

class decoder:
    def __init__(self):
        self.set_func = {}
        self.enter_dict = {}

    def add_func(self, set_func):
        self.set_func[set_func["name"]] = set_func["object"]

    # 処理重いって？ご愛敬！
    def opener(self, names, func, *args, **keywords):
        
        if names == []:
            result = func(self.enter_dict, *args, **keywords)
            return result

        name = names[0]
        with self.set_func[name] as f:
            self.enter_dict[name] = f

            names.pop(0)
            return self.opener(names, func, *args, **keywords)

    def ondef(self, func):
        def wrapper(*args, **keywords):
            names = list(self.set_func.keys())
            print(names)
            return self.opener(names, func)
        return wrapper

class setup:
    def __init__(self, master_add:int=1, test:bool=False):
        self.master_add = master_add
        self.print = custom_print(test).p
        self.funcs = {}

    def slave_set(self):
        # i2c機器を探す
        slave_adds = scan_i2c_bus(self.master_add)
        self.print(f"スレーブID{slave_adds}が見つかりました")

        UniDic = UnitsDict()

        for slave_add in slave_adds:
            if slave_add == 0x76 or 0x77:#無理やり実装。後できれいにしたい。
                slave_ins_file = "kansoku"
                slave_name = "thsensor"
                self.funcs[slave_name] = create_instance(slave_ins_file, slave_id, self.print)
                continue

            i2c_inst = I2C_class(int(slave_add,16), self.print)

            # そのスレーブが何なのか確認する
            slave_id = i2c_inst.ask(0)
            print(slave_id)
            try:
                slave_name = id_to_name(slave_id[0])
                self.print(f"{slave_name}が接続されていることを確認しました")
                self.funcs[slave_name] = create_instance(slave_ins_file,slave_name,i2c_inst)

            except:
                continue

    def usbdevice_set(self):
        


    def setup(self) -> dict:
        self.slave_set()
        self.usbdevice_set()


        return UniDic