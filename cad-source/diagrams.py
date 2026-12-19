import cairosvg, html
OUT='/home/claude/out/circuits'
FONT="font-family='DejaVu Sans, Arial, sans-serif'"
class S:
    def __init__(s,w,h,title):
        s.w,s.h=w,h; s.e=[f"<rect width='{w}' height='{h}' fill='#fbfbfa'/>",
          f"<text x='40' y='56' {FONT} font-size='34' font-weight='700' fill='#111'>{title}</text>"]
    def t(s,x,y,txt,size=16,color='#111',w='400',anchor='start'):
        s.e.append(f"<text x='{x}' y='{y}' {FONT} font-size='{size}' font-weight='{w}' fill='{color}' text-anchor='{anchor}'>{html.escape(txt)}</text>")
    def box(s,x,y,w,h,title,lines=(),fill='#fff',stroke='#222',tc='#111'):
        s.e.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='10' fill='{fill}' stroke='{stroke}' stroke-width='2.2'/>")
        s.t(x+14,y+28,title,19,tc,'700')
        for i,l in enumerate(lines): s.t(x+14,y+54+i*21,l,14.5,'#333')
    def line(s,pts,color,wd=3,dash=None,label=None,lx=None,ly=None):
        d=' '.join(('M' if i==0 else 'L')+f"{x},{y}" for i,(x,y) in enumerate(pts))
        da=f" stroke-dasharray='{dash}'" if dash else ''
        s.e.append(f"<path d='{d}' fill='none' stroke='{color}' stroke-width='{wd}'{da} stroke-linejoin='round'/>")
        if label:
            x,y=(lx,ly) if lx is not None else pts[len(pts)//2]
            s.e.append(f"<rect x='{x-4}' y='{y-15}' width='{len(label)*7.4+8}' height='20' fill='#fbfbfa' opacity='0.92'/>")
            s.t(x,y,label,13.5,color,'700')
    def save(s,name):
        svg=f"<svg xmlns='http://www.w3.org/2000/svg' width='{s.w}' height='{s.h}' viewBox='0 0 {s.w} {s.h}'>"+''.join(s.e)+"</svg>"
        open(f"{OUT}/{name}.svg",'w').write(svg)
        cairosvg.svg2png(bytestring=svg.encode(),write_to=f"{OUT}/{name}.png",output_width=s.w)
RED,ORG,BLUE,GRN,PUR,GRY,YEL='#c4161c','#e07a10','#1c5fd1','#1b9a3d','#7a3cc4','#666','#b8900a'

# ===================================================== 1) system wiring
d=S(2600,1700,"Autonomous mission quad: system wiring and power tree (rev A)")
d.t(40,90,"All grounds common at the ESC / BEC board. Pin tables come from the Holybro Pixhawk 6C Mini ports page and the Pi 5 40-pin header. Items marked (verify) are not confirmed against vendor drawings.",15,'#555')
d.box(60,200,380,250,"6S1P Li-ion pack",["22.2 V nominal, 25.2 V max","21700 cells, 4500 mAh class","XT60 male on pack, 12 AWG leads","Pack fuse / smoke-stopper on bench"],fill='#eaf1ff')
d.box(560,140,430,420,"4-in-1 ESC (6S, 36 x 36 board)",["BAT+/BAT- pads, 2 x bulk caps 8 x 12 mm","24 x DFN3.3 MOSFETs, 3 half-bridges per motor","MCU + 4 gate drivers + shunt on board","Motor pads M1..M4 (3 phase pads each)","8-pin JST-GH signal header (rear)","","Signal header (verify against vendor):","  DShot M1..M4, telemetry TX, current, GND"],fill='#f4f1ea')
d.box(560,640,430,300,"5 V BEC board (PM class, verify)",["VIN 6S from ESC BAT pads (tee at pads)","Output A: 5.3 V 3 A, Pixhawk POWER1","Output B: 5.0 V 5 A, Raspberry Pi 5","(board modeled as one unit; two rails needed)","POWER1 also reports VOLTAGE1 / CURRENT1"],fill='#fff3e6')
d.box(1240,140,520,470,"Holybro Pixhawk 6C Mini",["ArduPilot Copter, STM32H743","POWER1 (6p GH): 5V 5V CURR VOLT GND GND","TELEM1 (UART7): ELRS receiver, CRSF","TELEM2 (UART5): Pi 5 MAVLink2 @ 921600","GPS1 (10p GH): M10 GPS + compass + switch","GPS2 (UART8): MTF-01 flow / ToF (MSP)","FMU PWM OUT (AUX1-4): DShot to ESC M1-M4","FMU PWM OUT (AUX5): hook servo PWM","Servo rail VDD_SERVO needs external 5 V","MAIN OUT / CAN / I2C spare for expansion"],fill='#eef6ee')
d.box(1240,700,520,290,"Raspberry Pi 5 + active cooler",["5 V from BEC output B on GPIO pins 2/4, GND pin 6","UART0: GPIO14 TXD (pin 8), GPIO15 RXD (pin 10)","CSI0 22-pin: global-shutter camera","Fan header: cooler (3.3 V PWM)","Runs MAVSDK / pymavlink, AprilTag, mission logic"],fill='#f1f1fb')
d.box(1900,140,560,150,"Holybro M10 GPS (puck on mast)",["10-pin GH to GPS1, 5 V from FC rail","u-blox M10 GNSS + IST8310 class compass","safety switch + LED + buzzer pin"],fill='#fffdf0')
d.box(1900,320,560,130,"MicoAir MTF-01 (flow + ToF, down-facing)",["6-pin GH to GPS2, 5 V, MSP over UART (verify params)","SERIALn_PROTOCOL = MSP, RNGFND / FLOW type = MSP"],fill='#fffdf0')
d.box(1900,480,560,130,"ELRS 2.4 GHz receiver (CRSF)",["5 V, TX/RX to TELEM1 (UART7)","SERIAL1_PROTOCOL = 23 (RCIN)  kill switch on a TX channel"],fill='#fffdf0')
d.box(1900,640,560,130,"9 g servo (hook latch)",["Signal AUX5, +5 V from VDD_SERVO rail, GND","Hover-release delivery: latch opens over pad"],fill='#fffdf0')
d.box(1900,800,560,190,"Global-shutter camera (front bulkhead)",["M12 lens, 25 x 24 mm board","CSI-2 FFC to Pi CSI0 (cable pin count to verify)","Needs adapter cable if camera end is 15-pin"],fill='#fffdf0')
d.box(60,640,380,300,"4 x XING 2806.5 1300KV motors",["3-phase leads, 18 AWG silicone","Solder to ESC pads M1..M4","FL CW, FR CCW, RL CCW, RR CW","(prop rotation per ArduPilot QUAD X)","7040 3-blade props, 6S"],fill='#fdecec')
# power lines
d.line([(440,300),(560,300)],RED,6,label="6S  22.2 V",lx=455,ly=285)
d.line([(500,300),(500,740),(560,740)],RED,6)
d.line([(250,640),(250,560),(560,430)],GRY,0)  # spacer
d.line([(560,520),(500,520),(500,740)],RED,0)
d.line([(560,455),(440,455),(440,640)],GRN,0)
d.line([(560,560),(440,560),(440,700),(440,700)],RED,0)
d.line([(560,470),(400,470),(400,640)],GRN,5,label="3-phase x4 motor leads",lx=300,ly=520)
d.line([(990,780),(1100,780),(1100,230),(1240,230)],ORG,5,label="5.3 V POWER1",lx=1010,ly=770)
d.line([(990,870),(1170,870),(1170,830),(1240,830)],ORG,5,label="5 V 5 A to Pi",lx=1030,ly=895)
d.line([(990,200),(1240,200)],GRN,4,label="DShot600 M1-M4",lx=1060,ly=190)
d.line([(990,250),(1240,250)],BLUE,3,label="ESC telemetry (verify)",lx=1040,ly=268)
d.line([(1760,770),(1830,770),(1830,880),(1760,880)],BLUE,4,label="TELEM2 UART5  921600",lx=1720,ly=925) if False else None
d.line([(1500,610),(1500,700)],BLUE,5,label="TELEM2 <-> UART0  MAVLink2 921600",lx=1330,ly=665)
d.line([(1760,215),(1900,215)],BLUE,4,label="GPS1",lx=1810,ly=205)
d.line([(1760,380),(1900,380)],BLUE,4,label="GPS2 UART8",lx=1770,ly=370)
d.line([(1760,540),(1900,540)],BLUE,4,label="TELEM1 UART7",lx=1770,ly=530)
d.line([(1760,590),(1860,590),(1860,700),(1900,700)],GRN,3,label="AUX5 PWM",lx=1790,ly=742)
d.line([(1760,900),(1900,900)],GRY,4,label="CSI-2 (2 lanes)",lx=1770,ly=890)
d.line([(500,740),(500,940)],RED,0)
# legend + tables
lx=60
d.t(lx,1040,"Legend",22,'#111','700')
for i,(c,l) in enumerate([(RED,"6S battery power"),(ORG,"5 V power"),(GRN,"PWM / DShot / motor phase"),(BLUE,"UART / MAVLink / MSP"),(GRY,"camera CSI-2")]):
    d.line([(lx,1075+i*30),(lx+60,1075+i*30)],c,6); d.t(lx+75,1081+i*30,l,16)
tx=520
d.t(tx,1040,"Pixhawk 6C Mini ports used (JST-GH 1.25 mm, from Holybro docs)",22,'#111','700')
rows=[("POWER1 (6p)","1,2 +5V in | 3 CURRENT 3.3V | 4 VOLTAGE 3.3V | 5,6 GND"),
("TELEM1 (6p)","1 +5V | 2 UART7_TX | 3 UART7_RX | 4 CTS | 5 RTS | 6 GND"),
("TELEM2 (6p)","1 +5V | 2 UART5_TX | 3 UART5_RX | 4 CTS | 5 RTS | 6 GND   (leave pin 1 open toward Pi)"),
("GPS1 (10p)","1 +5V | 2 TX1 | 3 RX1 | 4 SCL1 | 5 SDA1 | 6 SAFETY_SW | 7 SAFETY_LED | 8 3V3 | 9 BUZZER- | 10 GND"),
("GPS2 (6p)","1 +5V | 2 UART8_TX | 3 UART8_RX | 4 I2C2_SCL | 5 I2C2_SDA | 6 GND"),
("FMU PWM OUT","S = FMU_CH1-6 signal (3.3 V) | + = VDD_SERVO (external 5 V) | - = GND")]
for i,(a,b) in enumerate(rows):
    d.t(tx,1078+i*34,a,16,'#111','700'); d.t(tx+190,1078+i*34,b,15,'#333')
d.t(tx,1300,"Raspberry Pi 5 header pins used",22,'#111','700')
for i,l in enumerate(["Pin 2 / 4: +5 V in from BEC output B (5 V, 5 A) | Pin 6: GND","Pin 8: GPIO14 TXD0  -> TELEM2 RX (Pixhawk pin 3)","Pin 10: GPIO15 RXD0 <- TELEM2 TX (Pixhawk pin 2)","Camera on CSI0 (22-pin 0.5 mm FPC), fan on 4-pin JST-SH"]):
    d.t(tx,1336+i*30,l,15.5,'#333')
d.t(60,1550,"5 V budget (typical / peak):  Pi 5 8 W / 25 W   Pixhawk 1.3 W   GPS 0.4 W   MTF-01 0.3 W   camera 1 W   ELRS RX 0.5 W   servo 1 W / 3.5 W stall",15.5,'#222','700')
d.t(60,1580,"Fit two BEC rails: 5 V 3 A (FC, GPS, flow, RX, servo) and 5 V 5 A (Pi). Add a 6S pack fuse or smoke stopper for first power-up. Keep all signal grounds star-tied at the BEC.",15.5,'#444')
d.t(60,1610,"ArduPilot starting params (verify against current docs): SERIAL2_PROTOCOL=2, SERIAL2_BAUD=921, SERIAL1_PROTOCOL=23, MOT_PWM_TYPE=6 (DShot600), SERVO9_FUNCTION=Mount/Gripper or RCIN channel for hook.",15.5,'#444')
d.save('system_wiring_diagram')

# ===================================================== 2) ESC power stage
def mos(s,x,y,label,color='#111'):
    # n-channel MOSFET symbol, drain up, source down, gate left; x,y = center of channel
    s.e.append(f"<g stroke='{color}' stroke-width='2.4' fill='none'>"
      f"<line x1='{x-30}' y1='{y}' x2='{x-12}' y2='{y}'/><line x1='{x-12}' y1='{y-20}' x2='{x-12}' y2='{y+20}'/>"
      f"<line x1='{x-5}' y1='{y-22}' x2='{x-5}' y2='{y-10}'/><line x1='{x-5}' y1='{y-6}' x2='{x-5}' y2='{y+6}'/><line x1='{x-5}' y1='{y+10}' x2='{x-5}' y2='{y+22}'/>"
      f"<line x1='{x-5}' y1='{y-16}' x2='{x+22}' y2='{y-16}'/><line x1='{x+22}' y1='{y-16}' x2='{x+22}' y2='{y-45}'/>"
      f"<line x1='{x-5}' y1='{y+16}' x2='{x+22}' y2='{y+16}'/><line x1='{x+22}' y1='{y+16}' x2='{x+22}' y2='{y+45}'/>"
      f"<line x1='{x-5}' y1='{y}' x2='{x+22}' y2='{y}'/><polygon points='{x+2},{y-4} {x+12},{y} {x+2},{y+4}' fill='{color}'/>"
      f"</g>")
    s.t(x+30,y+5,label,14,color,'700')
e=S(2600,1500,"4-in-1 ESC power stage: one motor channel in detail (x4 on the board)")
e.t(40,90,"Generic 6S BLDC ESC topology. Part numbers are not claimed: the board in the CAD is a generic 36 x 36 / 30.5 pattern stack. Replace with the chosen vendor schematic.",15,'#555')
# bus
e.line([(120,300),(1500,300)],RED,5); e.t(60,305,"BAT+",18,RED,'700'); e.t(130,285,"VBAT 22.2 V (25.2 max)",15,RED,'700')
e.line([(120,1020),(1500,1020)],'#222',5); e.t(60,1025,"BAT-",18,'#222','700')
# bulk caps and TVS
for x in (220,320):
    e.e.append(f"<g stroke='#222' stroke-width='3'><line x1='{x-18}' y1='640' x2='{x+18}' y2='640'/><path d='M{x-18},664 Q{x},650 {x+18},664' fill='none'/></g>")
    e.line([(x,300),(x,640)],RED,3); e.line([(x,664),(x,1020)],'#222',3)
e.t(150,720,"2 x 8 x 12 mm",15); e.t(150,742,"electrolytic bulk",15); e.t(150,764,"(value to confirm)",15)
e.line([(420,300),(420,470)],RED,3); e.e.append("<rect x='400' y='470' width='40' height='80' fill='none' stroke='#222' stroke-width='3'/>"); e.t(448,515,"2512 shunt",15); e.line([(420,550),(420,1020)],'#222',3)
e.t(450,535,"(bus current sense, to MCU ADC)",14,'#555')
# three half bridges
phx=[800,1050,1300]
for i,x in enumerate(phx):
    ph="ABC"[i]
    mos(e,x-20,420,f"Q{ph}H"); mos(e,x-20,640,f"Q{ph}L")
    e.line([(x+2,300),(x+2,375)],RED,3)
    e.line([(x+2,465),(x+2,595)],GRN,3)
    e.line([(x+2,685),(x+2,1020)],'#222',3)
    e.line([(x-50,420),(x-80,420),(x-80,760)],BLUE,2)
    e.line([(x-50,640),(x-70,640),(x-70,760)],BLUE,2)
    yy=500+i*30
    e.line([(x+2,530),(x+90,530)],GRN,4)
    e.t(x+96,535,f"phase {ph} to motor pad {ph}",15,GRN,'700')
# motor
e.e.append("<circle cx='1650' cy='520' r='110' fill='#fdecec' stroke='#222' stroke-width='3'/>"); e.t(1650,515,"BLDC",28,'#111','700','middle'); e.t(1650,548,"XING 2806.5",18,'#111','400','middle')
e.t(1520,670,"Motor: three phase wires to pads A, B, C of one block (M1..M4)",15,GRN,'700')
# gate driver, MCU
e.box(560,760,740,150,"3-phase gate driver (x1 per motor, 4x4 QFN, underside)",["Bootstrap diodes + caps, 6 gate resistors, dead-time set by MCU","Gate drive 10-12 V from LDO off VBAT","Low-side source returns through shunt for phase current (verify)"],fill='#eef0fb')
e.box(560,980-0+80,740,150,"MCU (QFN, underside)  +  5 V / 3.3 V buck",["Inputs: DShot signal from FC (AUX1-4), VBAT divider, shunt amp","Outputs: 6 gate PWMs, telemetry UART (to FC), status LED","3.3 V from 5 V buck off VBAT, MCU powered independent of FC"],fill='#eefaee') if False else None
e.box(1560,760,860,170,"MCU (QFN, underside)  +  5 V / 3.3 V buck",["Inputs: DShot signal from FC, VBAT divider, shunt amplifier","Outputs: 6 gate PWMs, telemetry UART to FC, status LED","3.3 V from a buck off VBAT so the MCU runs independent of the FC"],fill='#eefaee')
e.t(420,745,"gate lines (QxH, QxL) to driver",14,BLUE,"700")
e.line([(1300,835),(1560,835)],BLUE,3,label="PWM x6, ADC",lx=1340,ly=825)
e.t(60,1130,"Board layout facts in the CAD (matches the 3D model)",22,'#111','700')
for i,l in enumerate(["Top side: 24 x DFN 3.3 x 3.3 MOSFETs in four 3 x 2 blocks, 12 motor pads along the edges, 2 x BAT pads at the front edge, two electrolytic caps, 8-pin GH header at the rear.",
 "Underside: MCU QFN-48, 4 gate-driver QFNs, buck inductor, crystal, bypass MLCCs. Standoff holes on a 30.5 x 30.5 pattern (M3).",
 "Motor leads solder to the three pads of each block; battery leads solder to the two large front pads (12 AWG).",
 "Details are representative. The real schematic comes from the board vendor; this file documents the intended topology and the 3D layout."]):
    e.t(60,1166+i*32,l,16,'#333')
e.save('esc_power_stage')

# ===================================================== 3) connector / harness table
h=S(2600,1250,"Harness list: every cable on the aircraft (rev A)")
cols=[("Cable",60),("From",420),("To",900),("Wire / connector",1380),("Length (mm)",1950),("Note",2150)]
for c,x in cols: h.t(x,110,c,19,'#111','700')
rows=[("Battery main","XT60 male (pack)","ESC BAT+/- pads and BEC VIN","12 AWG silicone, XT60","~95","red/black, solder to pads"),
("Motor FL","ESC pads M1 A/B/C","XING 2806.5 FL","18 AWG silicone (stock)","~190","phase order sets rotation CW"),
("Motor FR","ESC pads M2 A/B/C","XING 2806.5 FR","18 AWG silicone","~190","CCW"),
("Motor RL","ESC pads M3 A/B/C","XING 2806.5 RL","18 AWG silicone","~190","CCW"),
("Motor RR","ESC pads M4 A/B/C","XING 2806.5 RR","18 AWG silicone","~190","CW"),
("ESC signal","ESC 8-pin GH header","Pixhawk FMU PWM OUT AUX1-4 + GND","28 AWG, GH to 3 x servo header","~120","verify ESC pinout"),
("FC power","BEC output A","Pixhawk POWER1 (6p GH)","26 AWG, GH 6-pin","~80","5.3 V, VOLTAGE1/CURRENT1"),
("Pi power","BEC output B","Pi 5 GPIO pins 2/4/6","22 AWG, 2.54 mm DuPont","~150","5 V 5 A"),
("MAVLink","Pixhawk TELEM2","Pi 5 GPIO 8/10/6","26 AWG, GH 6-pin to DuPont","~160","UART5, leave pin 1 open"),
("GPS","Pixhawk GPS1","M10 GPS","10-pin GH, 26 AWG","~230","through top plate cut-out"),
("Flow/ToF","Pixhawk GPS2","MTF-01","6-pin GH, 26 AWG","~190","MSP serial"),
("RC link","Pixhawk TELEM1","ELRS receiver","4 wires: 5 V, GND, TX, RX","~170","CRSF on UART7"),
("Hook servo","Pixhawk AUX5","9 g servo","3-pin servo lead","~190","VDD_SERVO powered externally"),
("Camera","Pi 5 CSI0","Global-shutter camera","22-pin 0.5 mm FFC","~250","bend radius > 5 mm"),
("Cooler fan","Pi 5 fan header","Active cooler","4-pin JST-SH","integral","")]
for i,r in enumerate(rows):
    y=150+i*58
    h.e.append(f"<rect x='40' y='{y-26}' width='2520' height='54' fill='{'#f1f1ee' if i%2==0 else '#fff'}'/>")
    for (c,x),v in zip(cols,r): h.t(x,y+6,v,16.5,'#222','700' if c=='Cable' else '400')
h.t(60,1060,"Lengths are routing estimates from the CAD, not measured. Add strain relief at the battery pads and heat-shrink every solder joint.",16,'#444')
h.save('harness_table')
print("ok")
