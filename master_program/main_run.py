import setup
import time
from camera import human_ditect


setuper = setup.setup()

human_ditecter = human_ditect()
print(human_ditecter)
setuper.add_func({"name":"th","object":human_ditecter})

@setuper.ondef
def check(a):
    print(a)
    a["units"]["rover"].set_speed(150)
    while not a["th"]["ditect_to_bool"]("middle"):
        time.sleep(1)
        a["units"]["rover"].led(True)
        time.sleep(1)
        a["units"]["rover"].led(False)

    a["units"]["rover"].led(True)
    a["units"]["mist"].spray(5)
    a["units"]["fan"].fan(5)


check()
