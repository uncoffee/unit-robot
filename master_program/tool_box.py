import importlib

def create_instance(file_name:str, object_name:str, *args:any, **kwargs:any):
    try:
        # 1. 文字列からモジュールを動的にインポート
        module = importlib.import_module(file_name)
        
        # 2. モジュールから「文字列の指定に一致するクラス」を取得
        TargetClass = getattr(module, object_name)
        
        # 3. 取得したクラスをインスタンス化して返す
        # (*args, **kwargs を渡すことで、引数があるコンストラクタにも対応)
        instance = TargetClass(*args, **kwargs)
        return instance
    
    except AttributeError:
        print(f"エラー: クラス '{object_name}' がモジュール内に見つかりません。")

def id_to_name(num:int) -> str:
    units_dict = {
        1:"rover",
        2:"mist",
        3:"sensor",
        4:"fan"

    }
    unit_name = units_dict.get(num)
    return unit_name

def list_mage(lisob:list[int]) -> str:
    result = ""
    for i in lisob:
        result += f"{bin(i)}"

    return result
        


        

