import cv2
import time
from ultralytics import YOLO
class camera:
    cap: any # 型名がわからない
    result_time = 0: int
    result_img: any # 型名がわからない
    cap_blank = 0.3
    functions = {}
    
    def __init__(self, camera_id:int=0, cap_blank:int=0): #open-cvでやってみたけど微妙だった。
        self.camera_id = camera_id
        camera.functions["cap_img"] = self.cap_img
        
    def __enter__(self):
        
        if camera.cap == None:
            camera.cap = cv2.VideoCapture(self.camera_id)
            if not camera.cap.isOpened():
                print("カメラの起動に失敗しました")
                return None

        return self.get_img

    def __exit__(self, *args):
        try:
            if self.cap is not None: #isの使い方覚えようね。
                self.cap.release()

        except:
            pass

    def cap_img(self):
        now = time.time()
        if now - self.result_time >= self.cap_blank:
            self.result_time = now 
            self.result_img = tuple(self.cap.read())
        
        return self.result_img

class human_ditect(camera):
    def __init__(self, threshold:float=0.80, model_path:str="yolov8n.pt"):
        self.model = YOLO(model_path)
        self.threshold = threshold
        human_ditect.functions["ditect_to_dict"] = self.ditect_to_dict
        human_ditect.functions["ditect_to_bool"] = self.ditect_to_bool

    def ditect_to_dict(self, reverse:bool=False) -> dict | None: # "shape":画像のXYサイズ,"persons"X座標が昇順になったXY座標のリスト。
        ret, frame = self.cap_img()

        # classes=[0] がperson
        result = self.model.predict(frame, classes=[0], conf=self.threshold)[0]
        boxes = result.boxes

        # Tensor型らしい。なにそれ。
        xywh_list = boxes.xywh.cpu().numpy().tolist()
        centers = [[box[0], box[1], box[2], box[3]] for box in xywh_list] # 検出したboxの中心座標のみ抽出

        # 左から右の順番で人の座標を返す。
        sorted_list = sorted(centers, key=lambda box: box[0], reverse=reverse) 
        return {"shape":result.orig_shape, "persons":sorted_list}

    def ditect_to_bool(self, x_spot:int | str="", margin:int=50) -> bool:
        ret, frame = self.cap_img()
        if type(x_spot) == str:
            if x_spot == "left":
                x_spot = 0

            elif x_spot == "right":
                x_spot = frame[1]

            else:
                x_spot = frame[1] / 2 #画面中央が実質初期値

        # classes=[0] がperson
        result = self.model.predict(frame, classes=[0], conf=self.threshold)[0]
        boxes = result.boxes

        # Tensor型らしい。なにそれ。
        xywh_list = boxes.xywh.cpu().numpy().tolist()
        for i in xywh_list:
            if abs(i[0] - x_spot) <= margin:
                return True

        return False