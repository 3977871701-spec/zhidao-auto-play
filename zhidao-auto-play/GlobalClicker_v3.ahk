; ================================================
; 智能全局连点器 v3.0
; 配对点击 + 多点位模式
; ================================================

#SingleInstance Force

; 全局变量
global isRunning := false
global totalClicks := 0
global cycleCount := 0
global startTime := 0
global maxDuration := 0
global currentTarget := 1

; 点位
global p1x := 0, p1y := 0
global p2x := 0, p2y := 0
global p1int := 500, p2int := 500
global durmin := 0, dursec := 30
global pointList := []

; 创建主界面
Gui, New, +Resize +MinSize620x600, Global Clicker v3.0
Gui, Color, 1a1a2e

; ==================== 标题区域 ====================
Gui, Font, s18 w700 c6366f1
Gui, Add, Text, x15 y15, Global Clicker v3.0

Gui, Font, s9 c666666
Gui, Add, Text, xRight yp+6 section, Pair + Multi Mode

; ==================== 状态栏 ====================
Gui, Font, s12 c888888
Gui, Add, Text, x15 y+25 vStatusText, Status: Ready

Gui, Font, s12 ccccccc
Gui, Add, Text, xRight yp vClickText, Clicks: 0

Gui, Font, s10 c666666
Gui, Add, Text, x15 y+5 vCycleText, Cycles: 0

; ==================== 左侧：配对模式 ====================
Gui, Font, s12 w700 ccccccc
Gui, Add, Text, x15 y+30 section, [1] Pair Mode

Gui, Font, s10 ccccccc
Gui, Add, CheckBox, x15 y+8 vPairCB gOnPairChange, Enable Pair Click Mode

; --- Point 1 ---
Gui, Font, s10 cf59e0b
Gui, Add, Text, x15 y+15 section, Point 1 (First Position)

Gui, Font, s9 ccccccc
Gui, Add, Text, x15 y+6, X:
Gui, Add, Edit, x+5 yp-2 w65 h22 vP1X gOnUpdate,
Gui, Add, Text, x+5 yp, Y:
Gui, Add, Edit, x+5 yp-2 w65 h22 vP1Y gOnUpdate,
Gui, Add, Button, x+10 yp-2 w65 h22 gGetP1, Get P1
Gui, Add, Button, x+5 yp w50 h22 gMoveP1, Move

Gui, Font, s9 ccccccc
Gui, Add, Text, x15 y+8, P1 -> P2 Interval (ms):
Gui, Add, Edit, x+5 yp-2 w80 h22 vP1Int gOnUpdate, 500

; --- Point 2 ---
Gui, Font, s10 c6366f1
Gui, Add, Text, x15 y+15 section, Point 2 (Second Position)

Gui, Font, s9 ccccccc
Gui, Add, Text, x15 y+6, X:
Gui, Add, Edit, x+5 yp-2 w65 h22 vP2X gOnUpdate,
Gui, Add, Text, x+5 yp, Y:
Gui, Add, Edit, x+5 yp-2 w65 h22 vP2Y gOnUpdate,
Gui, Add, Button, x+10 yp-2 w65 h22 gGetP2, Get P2
Gui, Add, Button, x+5 yp w50 h22 gMoveP2, Move

Gui, Font, s9 ccccccc
Gui, Add, Text, x15 y+8, P2 -> P1 Interval (ms):
Gui, Add, Edit, x+5 yp-2 w80 h22 vP2Int gOnUpdate, 500

; ==================== 右侧：多点位 ====================
Gui, Font, s12 w700 ccccccc
Gui, Add, Text, x330 y54 section, [2] Multi-Point Mode

Gui, Font, s9 c666666
Gui, Add, Text, x330 y+8 section, Add points to click sequentially

Gui, Font, s9
Gui, Add, Button, x330 y+8 w60 h22 gBtnAdd, Add
Gui, Add, Button, x+5 yp w50 h22 gBtnDel, Del
Gui, Add, Button, x+5 yp w50 h22 gBtnClear, Clear
Gui, Add, Button, x+5 yp w50 h22 gBtnSave, Save
Gui, Add, Button, x+5 yp w50 h22 gBtnLoad, Load

Gui, Font, s10 ccccccc
Gui, Add, ListBox, x330 y+8 w260 h200 vLstBox,

; ==================== 底部：时长设置 ====================
Gui, Font, s11 w700 ccccccc
Gui, Add, Text, x15 y+30 section, Duration Setting

Gui, Font, s9 ccccccc
Gui, Add, Text, x15 y+8, Minutes:
Gui, Add, Edit, x+5 yp-2 w45 h22 vDurMin gOnUpdate, 0
Gui, Add, Text, x+5 yp, Seconds:
Gui, Add, Edit, x+5 yp-2 w45 h22 vDurSec gOnUpdate, 30

; 快捷按钮
Gui, Font, s8 ccccccc
Gui, Add, Button, x+10 yp-2 w45 h22 gBtn30s, 30s
Gui, Add, Button, x+3 yp w45 h22 gBtn1m, 1min
Gui, Add, Button, x+3 yp w45 h22 gBtn5m, 5min
Gui, Add, Button, x+3 yp w45 h22 gBtn10m, 10min

; 预计
Gui, Font, s11 c6366f1
Gui, Add, Text, x15 y+10 vMaxTxt, Max clicks: --

Gui, Font, s11 cf59e0b
Gui, Add, Text, x+30 yp vRemainTxt, Remain: --:--

; ==================== 控制按钮 ====================
Gui, Font, s14 w700 cffffff
Gui, Add, Button, x15 y+25 w220 h50 vStartBtn gStartClick, [F2] START
Gui, Add, Button, x+10 yp w220 h50 vStopBtn gStopClick disabled, [F3] STOP

; 快捷键提示
Gui, Font, s8 c666666
Gui, Add, Text, x15 y+8, F1:Get P1 | Shift+F1:Get P2 | F2:Start | F3:Stop | ESC:Stop

; 显示窗口
Gui, Show, w620 h590

; 初始化
OnUpdate()
return

; ================================================
OnPairChange:
    ; nothing
return

OnUpdate:
    GuiControlGet, durmin,, DurMin
    GuiControlGet, dursec,, DurSec
    GuiControlGet, p1int,, P1Int
    GuiControlGet, p2int,, P2Int
    GuiControlGet, pairCB,, PairCB

    if (durmin = "" or durmin < 0)
        durmin := 0
    if (dursec = "" or dursec < 0)
        dursec := 0
    if (p1int = "" or p1int < 50)
        p1int := 500
    if (p2int = "" or p2int < 50)
        p2int := 500

    totalSec := durmin * 60 + dursec

    if (pairCB = 1) {
        cycleTime := (p1int + p2int) / 1000
        if (cycleTime > 0 and totalSec > 0) {
            cycles := Floor(totalSec / cycleTime)
            maxClicks := cycles * 2
            GuiControl,, MaxTxt, Max clicks: %maxClicks% (%cycles% cycles)
        } else {
            GuiControl,, MaxTxt, Max clicks: --
        }
    } else {
        cnt := pointList.MaxIndex()
        if (cnt > 0 and totalSec > 0) {
            maxClicks := Floor(totalSec / 0.5) * cnt
            GuiControl,, MaxTxt, Max clicks: ~%maxClicks%
        } else {
            GuiControl,, MaxTxt, Max clicks: --
        }
    }
    GuiControl,, RemainTxt, Remain: --:--
return

; ================================================
GetP1:
    CoordMode, Mouse, Screen
    MouseGetPos, mx, my
    GuiControl,, P1X, %mx%
    GuiControl,, P1Y, %my%
    p1x := mx, p1y := my
    GuiControl,, PairCB, 1
    ToolTip, P1 Set: %mx%, %my%
    SetTimer, KillTip, -2000
    OnUpdate()
return

GetP2:
    CoordMode, Mouse, Screen
    MouseGetPos, mx, my
    GuiControl,, P2X, %mx%
    GuiControl,, P2Y, %my%
    p2x := mx, p2y := my
    GuiControl,, PairCB, 1
    ToolTip, P2 Set: %mx%, %my%
    SetTimer, KillTip, -2000
    OnUpdate()
return

MoveP1:
    GuiControlGet, x,, P1X
    GuiControlGet, y,, P1Y
    if (x != "" and y != "") {
        CoordMode, Mouse, Screen
        MouseMove, %x%, %y%
    }
return

MoveP2:
    GuiControlGet, x,, P2X
    GuiControlGet, y,, P2Y
    if (x != "" and y != "") {
        CoordMode, Mouse, Screen
        MouseMove, %x%, %y%
    }
return

KillTip:
    ToolTip
return

; ================================================
BtnAdd:
    CoordMode, Mouse, Screen
    MouseGetPos, mx, my
    idx := pointList.MaxIndex() + 1
    pointList.Push({x: mx, y: my, name: "P" . idx})
    UpdateListBox()
    OnUpdate()
    ToolTip, Added: %mx%, %my%
    SetTimer, KillTip, -2000
return

BtnDel:
    GuiControlGet, sel,, LstBox
    if (sel >= 1 and sel <= pointList.MaxIndex()) {
        pointList.RemoveAt(sel)
        UpdateListBox()
        OnUpdate()
    }
return

BtnClear:
    if (pointList.MaxIndex() > 0) {
        pointList := []
        UpdateListBox()
        OnUpdate()
    }
return

BtnSave:
    SaveConfig()
return

BtnLoad:
    LoadConfig()
    UpdateListBox()
    OnUpdate()
return

UpdateListBox() {
    global
    GuiControl,, LstBox, |
    for i, p in pointList {
        GuiControl,, LstBox, % i . ". " . p.name . " (" . p.x . ", " . p.y . ")"
    }
}

; ================================================
SaveConfig() {
    GuiControlGet, p1xVal,, P1X
    GuiControlGet, p1yVal,, P1Y
    GuiControlGet, p2xVal,, P2X
    GuiControlGet, p2yVal,, P2Y
    GuiControlGet, durminVal,, DurMin
    GuiControlGet, dursecVal,, DurSec
    GuiControlGet, p1intVal,, P1Int
    GuiControlGet, p2intVal,, P2Int
    GuiControlGet, pairCBVal,, PairCB

    FileSelectFile, path, S16, clicker.json, Save Config, JSON (*.json)
    if (path = "")
        return
    if (!RegExMatch(path, "i)\.json$"))
        path .= ".json"

    content := "{"
    content .= "`n  ""pairMode"":" . (pairCBVal = 1 ? "true" : "false")
    content .= ",`n  ""p1x"":" . (p1xVal = "" ? 0 : p1xVal)
    content .= ",`n  ""p1y"":" . (p1yVal = "" ? 0 : p1yVal)
    content .= ",`n  ""p2x"":" . (p2xVal = "" ? 0 : p2xVal)
    content .= ",`n  ""p2y"":" . (p2yVal = "" ? 0 : p2yVal)
    content .= ",`n  ""p1int"":" . p1intVal
    content .= ",`n  ""p2int"":" . p2intVal
    content .= ",`n  ""durmin"":" . durminVal
    content .= ",`n  ""dursec"":" . dursecVal
    content .= "`n}"

    FileDelete, %path%
    FileAppend, %content%, %path%
    ToolTip, Saved!
    SetTimer, KillTip, -2000
}

LoadConfig() {
    FileSelectFile, path, S1, clicker.json, Load Config, JSON (*.json)
    if (path = "")
        return
    FileRead, content, %path%

    if (RegExMatch(content, """p1x"":\s*(\d+)", m))
        GuiControl,, P1X, % m1
    if (RegExMatch(content, """p1y"":\s*(\d+)", m))
        GuiControl,, P1Y, % m1
    if (RegExMatch(content, """p2x"":\s*(\d+)", m))
        GuiControl,, P2X, % m1
    if (RegExMatch(content, """p2y"":\s*(\d+)", m))
        GuiControl,, P2Y, % m1
    if (RegExMatch(content, """p1int"":\s*(\d+)", m)) {
        GuiControl,, P1Int, % m1
        p1int := m1
    }
    if (RegExMatch(content, """p2int"":\s*(\d+)", m)) {
        GuiControl,, P2Int, % m1
        p2int := m1
    }
    if (RegExMatch(content, """durmin"":\s*(\d+)", m))
        GuiControl,, DurMin, % m1
    if (RegExMatch(content, """dursec"":\s*(\d+)", m))
        GuiControl,, DurSec, % m1
    if (RegExMatch(content, """pairMode"":\s*(true|false)", m))
        GuiControl,, PairCB, % (m1 = "true" ? 1 : 0)

    ToolTip, Loaded!
    SetTimer, KillTip, -2000
}

; ================================================
; 快捷时长按钮
Btn30s:
    GuiControl,, DurMin, 0
    GuiControl,, DurSec, 30
    OnUpdate()
return

Btn1m:
    GuiControl,, DurMin, 1
    GuiControl,, DurSec, 0
    OnUpdate()
return

Btn5m:
    GuiControl,, DurMin, 5
    GuiControl,, DurSec, 0
    OnUpdate()
return

Btn10m:
    GuiControl,, DurMin, 10
    GuiControl,, DurSec, 0
    OnUpdate()
return

; ================================================
StartClick:
    GuiControlGet, pairCB
    GuiControlGet, durmin,, DurMin
    GuiControlGet, dursec,, DurSec
    GuiControlGet, p1int,, P1Int
    GuiControlGet, p2int,, P2Int
    GuiControlGet, p1xVal,, P1X
    GuiControlGet, p1yVal,, P1Y
    GuiControlGet, p2xVal,, P2X
    GuiControlGet, p2yVal,, P2Y

    if (durmin = "")
        durmin := 0
    if (dursec = "")
        dursec := 0
    if (p1int = "")
        p1int := 500
    if (p2int = "")
        p2int := 500

    maxDuration := durmin * 60 + dursec

    if (pairCB = 1) {
        if (p1xVal = "" or p1yVal = "" or p2xVal = "" or p2yVal = "") {
            MsgBox, Please set both points first!
            return
        }
        p1x := p1xVal, p1y := p1yVal
        p2x := p2xVal, p2y := p2yVal
        currentTarget := 1
    } else {
        if (pointList.MaxIndex() = 0) {
            MsgBox, Please add points in Multi-Point list!
            return
        }
    }

    isRunning := true
    totalClicks := 0
    cycleCount := 0
    startTime := A_TickCount

    GuiControl,, StatusText, Status: Running...
    GuiControl, Disable, StartBtn
    GuiControl, Enable, StopBtn

    SetTimer, UpdateTimer, 100

    if (pairCB = 1) {
        SetTimer, DoClick, %p1int%
    } else {
        SetTimer, DoClick, 500
    }
return

; ================================================
DoClick:
    if (!isRunning) {
        SetTimer, DoClick, Off
        return
    }

    elapsed := (A_TickCount - startTime) / 1000
    if (elapsed >= maxDuration) {
        GoSub, StopClick
        return
    }

    GuiControlGet, pairCB

    if (pairCB = 1) {
        if (currentTarget = 1) {
            Click, %p1x%, %p1y%, 0
            currentTarget := 2
            SetTimer, DoClick, %p2int%
        } else {
            Click, %p2x%, %p2y%, 0
            currentTarget := 1
            SetTimer, DoClick, %p1int%
        }
        totalClicks += 2
        cycleCount++
        GuiControl,, CycleText, Cycles: %cycleCount%
    } else {
        static idx := 1
        if (idx > pointList.MaxIndex())
            idx := 1
        p := pointList[idx]
        Click, %p.x%, %p.y%, 0
        idx++
        totalClicks++
    }

    GuiControl,, ClickText, Clicks: %totalClicks%
return

; ================================================
UpdateTimer:
    if (!isRunning) {
        SetTimer, UpdateTimer, Off
        return
    }

    elapsed := (A_TickCount - startTime) / 1000
    remain := maxDuration - elapsed

    if (remain < 0)
        remain := 0

    mins := Floor(remain / 60)
    secs := Mod(Floor(remain), 60)

    if (mins < 10)
        minsStr := "0" . mins
    else
        minsStr := mins

    if (secs < 10)
        secsStr := "0" . secs
    else
        secsStr := secs

    GuiControl,, RemainTxt, Remain: %minsStr%:%secsStr%
return

; ================================================
StopClick:
    isRunning := false
    SetTimer, DoClick, Off
    SetTimer, UpdateTimer, Off

    GuiControl,, StatusText, % "Status: Stopped (" . totalClicks . ")"
    GuiControl, Enable, StartBtn
    GuiControl, Disable, StopBtn
return

; ================================================
; 热键
F1::
    GoSub, GetP1
return

+F1::
    GoSub, GetP2
return

F2::
    GoSub, StartClick
return

F3::
    GoSub, StopClick
return

ESC::
    GoSub, StopClick
return

; ================================================
GuiClose:
    if (isRunning) {
        isRunning := false
        Sleep, 100
    }
    ExitApp
