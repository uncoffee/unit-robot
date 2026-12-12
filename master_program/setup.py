from i2c import I2C_class, scan_i2c_bus
from tool_box import create_instance, id_to_name
from units import UnitsDict    

class setup:
    set_func = {}
    enter_dict = {}
    def __init__(self):
        pass

    def add_func(self, set_func):
        setup.set_func[set_func["name"]] = set_func["object"]

    # 処理重いって？ご愛敬！
    def opener(self, names, func, *args, **keywords):
        if names == []:
            result = func(setup.enter_dict, *args, **keywords)
            return result

        name = names[0]
        with setup.set_func[name] as f:
            if not f == None:
                setup.enter_dict[name] = f

            else:
                print(f"{name}:の設定に失敗しました")

            names.pop(0)
            return setup.opener(self, names, func, *args, **keywords)

    def ondef(self, func):
        def wrapper(*args, **keywords):
            slave_isnt = slave_manager()
            unit_isnt = unit_manager()
            self.add_func({"name":"units","object":unit_isnt})
            self.add_func({"name":"slave","object":slave_isnt})
            names = list(setup.set_func.keys())
            print(names)
            return self.opener(names, func)
        return wrapper


class slave_manager:
    def __init__(self, master_add:int=1):
        self.master_add = master_add
        self.slaves = {}

    def search_set(self):
        slave_adds = scan_i2c_bus(self.master_add)
        for slave_add in slave_adds:
            slave_add_int = int(slave_add, 16)
            if slave_add_int == 0x77 or slave_add_int == 0x76:
                slave_ins_file = "kansoku"
                slave_name = "thsensor"
                self.slaves[slave_name] = create_instance(slave_ins_file, slave_name)
                continue

        return self.slaves

    def __enter__(self):
        getdict = self.search_set()
        if getdict == {}:
            return None

        return getdict

    def __exit__(self, *args):
        pass


class unit_manager:
    def __init__(self, master_add:int=1):
        self.master_add = master_add
        self.funcs = {}

    def search_set(self):
        # i2c機器を探す
        slave_adds = scan_i2c_bus(self.master_add)
        print(f"スレーブID{slave_adds}が見つかりました")

        UniDic = UnitsDict()
        

        for slave_add in slave_adds:
            slave_add_int = int(slave_add, 16)
            i2c_inst = I2C_class(slave_add_int)

            # そのスレーブが何なのか確認する
            slave_id = i2c_inst.ask(0)
            print(slave_id)
            if not slave_id:
                continue

            try:
                slave_name = id_to_name(slave_id[0])
                if slave_name is None:
                    continue
                print(f"{slave_name}が接続されていることを確認しました")
                UniDic[slave_name] = create_instance("units", slave_name, i2c_inst)

            except Exception as e:
                print(f"[Error] スレーブ初期化に失敗しました ({slave_add}): {e}")
                continue

        self.funcs = UniDic
        return UniDic

    def __enter__(self):
        return self.search_set()

    def __exit__(self, *args):
        pass