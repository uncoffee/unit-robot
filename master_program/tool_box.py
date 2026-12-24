import importlib
import json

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

def list_mage(lisob:list[int]) -> str:
    result = ""
    for i in lisob:
        result += f"{i:08b}"

    return result

def json_to_dict(file_path):
    """
    指定されたパスのJSONファイルを読み込み、辞書型として返す関数
    :param file_path: JSONファイルのパス (例: 'data.json')
    :return: 変換された辞書データ（エラー時はNone）
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            # json.load() でファイルの中身を辞書（dict）に変換
            data = json.load(f)
            return data
            
    except FileNotFoundError:
        print(f"[Error] ファイルが見つかりません: {file_path}")
        return None
    except json.JSONDecodeError as e:
        print(f"[Error] JSONのパース（解析）に失敗しました: {e}")
        return None
        


        

