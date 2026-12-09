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