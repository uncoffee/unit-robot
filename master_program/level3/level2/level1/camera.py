import time
class camera:
    cap: # 型名がわからない
    result_time: int
    result_img: # 型名がわからない
    def __init__(self, camera_id:int=0): #open-cvでやってみたけど微妙だった。
        self.camera_id = camera_id
        
    def __enter__(self):
        camera.cap = cv2.VideoCapture(self.camera_id)
        if not camera.cap.isOpened():
            return None

        else:
            return self.get_img

    def __exit__(self, *args):
        try
            if self.cap is not None: #isの使い方覚えようね。
                self.cap.release()

    @staticmethod
    def get_img(self):
        if time.time() - self.result_time > 0.3:
            self.result_img = tuple(self.cap.read())
            return self.result_img

import time

camera_inst = YOLOCamera(threshold=0.70)
@camera_inst.add_func
def camera_check(camera):
    while True:
        result = camera()
        print(result)

        persons_dict = result["persons"]

        if not persons_dict == []:
            print(result)

            if 290 < persons_dict[0][0] < 330:
                print("映ったよ")
                break

        time.sleep(1)


camera_inst = YOLOCamera(threshold=0.70)
@camera_inst.serch_value_func(1)
def value_serch(func):
    print(func)



if __name__ == "__main__":
    camera_check()
