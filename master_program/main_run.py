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
    a["units"]["fan"].led(True)
    a["units"]["fan"].fan(5)

    time.sleep(5)
    a["units"]["fan"].led(False)


    
    # a["units"]["rover"].set_speed(150)
    # while not a["th"]["ditect_to_bool"]("middle"):
    #     time.sleep(1)
    #     a["units"]["rover"].left(2)

    # a["units"]["rover"].stop()
    # a["units"]["mist"].spray(5)
    # a["units"]["fan"].fan(5)


check()
