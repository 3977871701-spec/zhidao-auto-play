; 测试版 - 最小化版本
#SingleInstance Force

Gui, New, , Simple Clicker Test
Gui, Color, 1a1a2e

Gui, Font, s14 w700 c6366f1
Gui, Add, Text, center, Simple Clicker Test

Gui, Font, s10 ccccccc
Gui, Add, Button, x20 y50 w100 h30 gGetPos, Get Mouse
Gui, Add, Button, x130 y50 w100 h30 gStart, Start
Gui, Add, Button, x240 y50 w100 h30 gStop, Stop

Gui, Add, Text, x20 y90 vInfo, Position: --

Gui, Font, s10
Gui, Add, CheckBox, x20 y130 vCB1, Pair Mode
Gui, Add, Text, x20 y160, P1->P2 Interval:
Gui, Add, Edit, x120 y158 w80, 500
Gui, Add, Text, x20 y190, P2->P1 Interval:
Gui, Add, Edit, x120 y188 w80, 500

Gui, Show, w380 h250
return

GetPos:
    MouseGetPos, x, y
    GuiControl,, Info, Position: %x%, %y%
    ToolTip, %x%, %y%
    SetTimer, TT, -1500
return

TT:
    ToolTip
return

Start:
    GuiControlGet, CB
    if (CB = 1)
        ToolTip, Pair Mode On
    else
        ToolTip, Multi-Point Mode
    SetTimer, TT, -1500
return

Stop:
    ToolTip, Stopped
    SetTimer, TT, -1500
return

GuiClose:
    ExitApp
