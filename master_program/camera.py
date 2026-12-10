import cv2
import time
class camera:
    cap: any # 型名がわからない
    result_time: int
    result_img: any # 型名がわからない
    
    def __init__(self, camera_id:int=0): #open-cvでやってみたけど微妙だった。
        self.camera_id = camera_id
        
    def __enter__(self):
        camera.cap = cv2.VideoCapture(self.camera_id)
        if not camera.cap.isOpened():
            print("カメラの起動に失敗しました")
            return None

        else:
            return self.get_img

    def __exit__(self, *args):
        try:
            if self.cap is not None: #isの使い方覚えようね。
                self.cap.release()

        except:
            pass

    @staticmethod
    def get_img(self):
        if time.time() - self.result_time > 0.3:
            self.result_img = tuple(self.cap.read())
            return self.result_img



#if 290 < persons_dict[0][0] < 330: