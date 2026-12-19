import math
# ---------- global layout (mm). X forward, Y left, Z up. Z=0 is the underside of the bottom plate.
WHEELBASE = 340.0                       # motor to motor, diagonal
MX = WHEELBASE / 2 / math.sqrt(2)       # motor center |x| = |y|
PROP_D = 177.8                          # 7 inch
PROP_R = PROP_D / 2
T_BOT, T_TOP = 4.0, 2.5                 # carbon plate thickness
Z_BOT_TOP = T_BOT                       # top face of bottom plate
Z_TOP = 47.0                            # underside of top plate
MOTOR_D, MOTOR_H = 35.06, 21.3          # iFlight XING 2806.5 (RMRC listing)
MOTOR_PATTERN = 19.0                    # M3 square pattern (verify vs iFlight drawing)
Z_PROP = Z_BOT_TOP + MOTOR_H + 3.0      # prop plane (hub underside)
# stack
STACK_X = 36.0
STACK_PAT = 30.5
# densities g/cc
RHO_CARBON, RHO_AL, RHO_PRINT = 1.60, 2.70, 0.55   # print = PETG at ~25% infill, effective
