# クラスの型
if False:
    class a:
        def pa():
            print("a")

    b = a()

    print(b)

    # dictの実験
    dict1 = {"a":"A"}

    print(dict1.items()[1])

#デコーダの実験

class counter:
    def __init__(self):
        self.count = 0

    def c(self):
        self.count += 1
        return self.count


class kansoku:
    def __init__(self, counter, name):
        self.counter = counter
        self.name = name

    def func(self):
        print(f"{self.counter.c()}/{self.name}: func")

    def __enter__(self):
        print(f"{self.counter.c()}/{self.name}: enter")
        return self.func

    def __exit__(self, *args):
        print(f"{self.counter.c()}/{self.name}: exit")
    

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
    
if __name__ == "__main__":
    int1 = 256
    bits = bin(int1)
    print(bits.count("1"))
    inst = counter()
    a = kansoku(inst,"a")
    b = kansoku(inst,"b")

    deco = decoder()

    deco.add_func({"name":"a", "object":a})
    deco.add_func({"name":"b", "object":b})

    @deco.ondef
    def check(funcs):
        print(funcs)
        funcs["a"]()
        funcs["b"]()

    check()

    a = {"a"} - {""}

    if a == set():
        print("aaaaaaaaaaaaaaaaaa")