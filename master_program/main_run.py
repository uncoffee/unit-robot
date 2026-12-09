from start_up import setup
import time
setup_inst = setup(True)

@setup_inst.ondef
def check(a):
    print(a)

check()
