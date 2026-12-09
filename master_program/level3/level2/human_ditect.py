import cv2
from ultralytics import YOLO

class camera_funcs:
    def __init__(self, threshold:float=0.80, model_path:str="yolov8n.pt", camera_func):
        self.camera_func = camera_func
        self.model = YOLO(model_path)
        self.threshold = threshold

    def search_human(self) -> dict | None: # "shape":画像のXYサイズ,"persons"X座標が昇順になったXY座標のリスト。
        ret, frame = self.cap.read()
        if not ret:
            print("フレームの取得に失敗しました。")
            return None

        # classes=[0] がperson
        result = self.model.predict(frame, classes=[0], conf=self.threshold)[0] 
        boxes = result.boxes

        # Tensor型らしい。なにそれ。
        xywh_list = boxes.xywh.cpu().numpy().tolist()
        centers = [[box[0], box[1], box[3]] for box in xywh_list] # 検出したboxの中心座標のみ抽出

        # 左から右の順番で人の座標を返す。
        sorted_list = sorted(centers, key=lambda box: box[0]) 
        return {"shape":result.orig_shape, "persons":sorted_list}

    def serch_value(self, pura_mai, m):
        x, y, h = 0, 0, 0
        for _ in range(10):
            ret, frame = self.cap.read()
            if not ret:
                print("フレームの取得に失敗しました。")
                return None

            # classes=[0] がperson
            result = self.model.predict(frame, classes=[0], conf=self.threshold)[0] 
            boxes = result.boxes

            # Tensor型らしい。なにそれ。
            xywh_list = boxes.xywh.cpu().numpy().tolist()
            x, y, h += xywh_list[0][0], xywh_list[0][1], xywh_list[0][3]
        x, y, h /= 10, 10, 10

        while True:
            distance_m = ((640 * h) / pixel_height) / 100.0

            if not self.m - 0.1 < distance_m:
                pixel_height =- 10

            elif not distance_m < self.m + 0.1:
                pixel_height =- 1

            else:
                break

        return {"xy":[x,y], "syouten":pixel_height}