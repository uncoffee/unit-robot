from i2c import I2C_class, scan_i2c_bus
from tool_box import create_instance, custom_print, id_to_name
from units import UnitsDict

class setup:
    def __init__(self,test_mode:bool=False):
        self.set_func = {}
        self.enter_dict = {}
        self.print = custom_print(test_mode).p

    def add_func(self, set_func):
        self.set_func[set_func["name"]] = set_func["object"]

    # 処理重いって？ご愛敬！
    def opener(self, names, func, *args, **keywords):
        
        if names == []:
            result = func(self.enter_dict, *args, **keywords)
            return result

        name = names[0]
        with self.set_func[name] as f:
            if not f == None:
                self.enter_dict[name] = f

            else:
                print(f"{name}:の設定に失敗しました")

            names.pop(0)
            return self.opener(names, func, *args, **keywords)

    def ondef(self, func):
        def wrapper(*args, **keywords):
            units_isnt = unit_controller(self.print)
            self.add_func({"name":"units","object":units_isnt})
            names = list(self.set_func.keys())
            print(names)
            return self.opener(names, func)
        return wrapper

class unit_controller:
    def __init__(self, printer, master_add:int=1):
        self.master_add = master_add
        self.print = printer
        self.funcs = {}

    def slave_set(self):
        # i2c機器を探す
        slave_adds = scan_i2c_bus(self.master_add)
        self.print(f"スレーブID{slave_adds}が見つかりました")

        UniDic = UnitsDict()

        for slave_add in slave_adds:
            if slave_add == 0x76 or slave_add == 0x77:#無理やり実装。後できれいにしたい。
                slave_ins_file = "kansoku"
                slave_name = "thsensor"
                self.funcs[slave_name] = create_instance(slave_ins_file, slave_name, self.print)
                continue
            
            i2c_inst = I2C_class(int(slave_add,16), self.print)

            # そのスレーブが何なのか確認する]
            print("ここまではきた")
            slave_id = i2c_inst.ask(0)
            print(slave_id)
            try:
                slave_name = id_to_name(slave_id[0])
                self.print(f"{slave_name}が接続されていることを確認しました")
                self.funcs[slave_name] = create_instance(slave_ins_file,slave_name,i2c_inst)

            except:
                continue

    def __enter__(self):
        return self.slave_set()

    def __exit__(self, *args):
        pass