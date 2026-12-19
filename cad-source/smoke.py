import time, traceback
import parts as P
tests = {
 "bottom_plate": lambda: P.bottom_plate(),
 "top_plate": lambda: P.top_plate(),
 "standoffs": lambda: P.standoffs(),
 "motor": lambda: P.motor(),
 "propeller": lambda: P.propeller(True),
 "prop_guard": lambda: P.prop_guard(1,1),
 "leg": lambda: P.leg(1,1),
 "esc": lambda: P.esc(),
 "fc_carrier": lambda: P.fc_carrier(),
 "pixhawk": lambda: P.pixhawk(),
 "pi5": lambda: P.pi5(),
 "gs_camera": lambda: P.gs_camera(),
 "bulkhead": lambda: P.bulkhead(),
 "gps_mast": lambda: P.gps_mast(),
 "gps_unit": lambda: P.gps_unit(),
 "flow_bracket": lambda: P.flow_bracket(),
 "mtf01": lambda: P.mtf01(),
 "battery": lambda: P.battery(),
 "straps": lambda: P.straps(),
 "rx": lambda: P.rx_module(),
 "hook": lambda: P.hook_assembly(),
 "servo": lambda: P.micro_servo(),
 "latch": lambda: P.latch_arm(),
 "payload": lambda: P.payload_ref(),
}
for k,f in tests.items():
    t=time.time()
    try:
        r=f(); print(f"OK   {k:14s} {time.time()-t:5.1f}s")
    except Exception as e:
        print(f"FAIL {k:14s} {type(e).__name__}: {str(e)[:120]}")
