from start_up import setup
from ultralytics import YOLO

class human_ditect:
    def __init__(self, camera_func, threshold:float=0.80, model_path:str="yolov8n.pt"):
        self.camera_func = camera_func
        self.model = YOLO(model_path)
        self.threshold = threshold

    def search_human(self) -> dict | None: # "shape":画像のXYサイズ,"persons"X座標が昇順になったXY座標のリスト。
        ret, frame = self.camera_func()

        # classes=[0] がperson
        result = self.model.predict(frame, classes=[0], conf=self.threshold)[0]
        boxes = result.boxes

        # Tensor型らしい。なにそれ。
        xywh_list = boxes.xywh.cpu().numpy().tolist()
        centers = [[box[0], box[1], box[3]] for box in xywh_list] # 検出したboxの中心座標のみ抽出

        # 左から右の順番で人の座標を返す。
        sorted_list = sorted(centers, key=lambda box: box[0]) 
        return {"shape":result.orig_shape, "persons":sorted_list}