; ================================================
; 智能全局连点器 v2.0
; 支持多屏幕、多点位、分钟级定时
; 使用方法：双击运行，或编译成 exe
; ================================================

#SingleInstance Force
#Persistent
#Include %A_ScriptDir%\clicker_lib.ahk

; 全局变量
global clickPoints := []
global isRunning := false
global isPaused := false
global totalClicks := 0
global maxClicks := 0
global clickInterval := 500
global durationMinutes := 0
global durationSeconds := 30
global startTime := 0
global GuiHwnd := 0

; 创建主窗口
CreateMainGui()

; 创建托盘菜单
TrayMenu := TrayMenu()
Menu, Tray, Add, 显示主界面, :TrayMenu
Menu, Tray, Add
Menu, Tray, Add, 退出, ExitApp

return

; ================================================
CreateMainGui() {
    global
    Gui, New, +HwndGuiHwnd +Resize +MinSize500x650, ⚡ 智能全局连点器 v2.0
    GuiHwnd := GuiHwnd

    ; 颜色定义
    BG := "1a1a2e"
    Panel := "16213e"
    Accent := "6366f1"
    Success := "10b981"
    Danger := "ef4444"
    Text := "e0e0e0"
    Dim := "888888"

    Gui, Color, %BG%

    ; 标题
    Gui, Font, s20 w700 c%Accent%
    Gui, Add, Text, x15 y15, ⚡ 智能全局连点器

    Gui, Font, s10 c%Dim%
    Gui, Add, Text, xRight yp+5 section, 全局 · 多点位 · 跨屏幕

    ; 状态栏
    Gui, Font, s12 c%Dim%
    Gui, Add, Text, x15 y+20 w300 h25 vStatusText, ⏸️ 待机中

    Gui, Font, s12 c%Text%
    Gui, Add, Text, xRight yp w200 h25 vClickCount, 已点击: 0 次

    ; ===== 点位列表区域 =====
    Gui, Font, s12 w700 c%Text%
    Gui, Add, Text, x15 y+25, 📍 点击点位

    Gui, Font, s9
    Gui, Add, Button, x15 y+10 w140 h30, 🎯 添加当前鼠标
    Gui, Add, Button, x+5 yp w100 h30, 🗑️ 删除
    Gui, Add, Button, x+5 yp w80 h30, 🧹 清空
    Gui, Add, Button, x+5 yp w80 h30, 💾 保存
    Gui, Add, Button, x+5 yp w80 h30, 📂 加载

    Gui, Font, s10 c%Text%
    Gui, Add, ListBox, x15 y+10 w400 h280 vPointList gOnListBoxClick, 

    ; ===== 设置区域 =====
    Gui, Font, s11 w700 c%Text%
    Gui, Add, Text, x435 y45 section, ⏱️ 点击时长

    ; 分钟秒输入
    Gui, Font, s10 c%Text%
    Gui, Add, Text, x435 y+10, 分钟:
    Gui, Add, Edit, x+5 yp-2 w60 h25 vDurationMin gUpdateDisplay, 0
    Gui, Add, Text, x+5 yp, 秒:
    Gui, Add, Edit, x+5 yp-2 w60 h25 vDurationSec gUpdateDisplay, 30

    ; 快捷时长按钮
    Gui, Font, s9 c%Text%
    Gui, Add, Button, x435 y+10 w60 h25, 30秒
    Gui, Add, Button, x+5 yp w60 h25, 1分钟
    Gui, Add, Button, x+5 yp w60 h25, 5分钟
    Gui, Add, Button, x+5 yp w60 h25, 10分钟
    Gui, Add, Button, x+5 yp w60 h25, 30分钟

    Gui, Font, s11 w700 c%Text%
    Gui, Add, Text, x435 y+25, ⚡ 点击间隔

    Gui, Font, s10 c%Text%
    Gui, Add, Text, x435 y+10, 间隔:
    Gui, Add, Edit, x+5 yp-2 w80 h25 vClickInterval gUpdateDisplay, 500
    Gui, Add, Text, x+5 yp, ms

    ; 快捷间隔按钮
    Gui, Font, s9 c%Text%
    Gui, Add, Button, x435 y+10 w60 h25, 100ms
    Gui, Add, Button, x+5 yp w60 h25, 200ms
    Gui, Add, Button, x+5 yp w60 h25, 500ms
    Gui, Add, Button, x+5 yp w60 h25, 1秒
    Gui, Add, Button, x+5 yp w60 h25, 2秒

    ; 剩余时间
    Gui, Font, s11 c%Dim%
    Gui, Add, Text, x435 y+25 vRemainingTime, 剩余时间: --:--

    ; 剩余点击
    Gui, Font, s11 c%Dim%
    Gui, Add, Text, x435 y+10 vRemainingClicks, 预计最大: -- 次

    ; ===== 控制按钮 =====
    Gui, Font, s14 w700 cWhite
    Gui, Add, Button, x15 y+30 w180 h50 vStartBtn gStartClicking, ▶️ 开始 (F2)
    Gui, Add, Button, x+10 yp w180 h50 vStopBtn gStopClicking disabled, ⏹️ 停止 (F3)

    ; 提示
    Gui, Font, s9 c%Dim%
    Gui, Add, Text, xRight y+15, F1:添加 | F2:开始 | F3:停止 | ESC:停止

    ; 加载保存的点位
    LoadPoints()

    ; 显示窗口
    Gui, Show, w650 h620

    ; 绑定热键
    Hotkey, F1, AddCurrentMouse
    Hotkey, F2, StartClicking
    Hotkey, F3, StopClicking
    Hotkey, ESC, StopClicking

    UpdatePointList()
    UpdateDisplay()
}

; ================================================
UpdatePointList() {
    global
    GuiControl,, PointList, |
    for i, point in clickPoints {
        GuiControl,, PointList, % i . ". " . point.name . " (" . point.x . ", " . point.y . ")"
    }
}

; ================================================
UpdateDisplay() {
    global
    GuiControlGet, DurationMin,, DurationMin
    GuiControlGet, DurationSec,, DurationSec
    GuiControlGet, ClickInterval,, ClickInterval

    if (DurationMin = "")
        DurationMin := 0
    if (DurationSec = "")
        DurationSec := 0
    if (ClickInterval = "")
        ClickInterval := 500

    totalSeconds := DurationMin * 60 + DurationSec
    intervalSec := ClickInterval / 1000

    if (intervalSec > 0 and totalSeconds > 0) {
        maxClicks := Floor(totalSeconds / intervalSec)
        GuiControl,, RemainingClicks, 预计最大: %maxClicks% 次
        maxClicksGlobal := maxClicks
    } else {
        GuiControl,, RemainingClicks, 预计最大: -- 次
        maxClicksGlobal := 0
    }

    ; 更新开始按钮状态
    if (clickPoints.Length() > 0) {
        GuiControl, Enable, StartBtn
    } else {
        GuiControl, Disable, StartBtn
    }
}

; ================================================
AddCurrentMouse:
    CoordMode, Mouse, Screen
    MouseGetPos, mx, my
    name := "点 " . (clickPoints.Length() + 1)
    clickPoints.Push({x: mx, y: my, name: name})
    UpdatePointList()
    SavePoints()
    UpdateDisplay()
    ToolTip, ✓ 已添加: %mx%, %my%
    SetTimer, RemoveToolTip, -1500
return

RemoveToolTip:
    ToolTip
return

; ================================================
OnListBoxClick:
return

; ================================================
Button🎯添加当前鼠标:
    GoSub, AddCurrentMouse
return

; ================================================
Button🗑️删除:
    GuiControlGet, PointList
    if (PointList >= 1) {
        clickPoints.RemoveAt(PointList)
        UpdatePointList()
        SavePoints()
        UpdateDisplay()
    }
return

; ================================================
Button🧹清空:
    if (clickPoints.Length() > 0) {
        clickPoints := []
        UpdatePointList()
        SavePoints()
        UpdateDisplay()
    }
return

; ================================================
Button💾保存:
    SavePoints()
    ToolTip, ✓ 已保存 % clickPoints.Length() . " 个点位"
    SetTimer, RemoveToolTip, -1500
return

; ================================================
Button📂加载:
    LoadPoints()
    UpdatePointList()
    UpdateDisplay()
    ToolTip, ✓ 已加载 % clickPoints.Length() . " 个点位"
    SetTimer, RemoveToolTip, -1500
return

; ================================================
SavePoints() {
    global
    try {
        json := "{`n"
        for i, point in clickPoints {
            if (i > 1)
                json .= ",`n"
            json .= "  {`"x`":" . point.x . ",`"y`":" . point.y . ",`"name`":`"" . point.name . "`"}"
        }
        json .= "`n}"
        
        FileSelectFile, filePath, S16,, 保存点位文件, JSON文件 (*.json)
        if (filePath != "") {
            if (!RegExMatch(filePath, "\.json$"))
                filePath .= ".json"
            FileDelete, %filePath%
            FileAppend, %json%, %filePath%
        }
    }
}

; ================================================
LoadPoints() {
    global
    try {
        FileSelectFile, filePath, S1,, 加载点位文件, JSON文件 (*.json)
        if (filePath != "") {
            FileRead, content, %filePath%
            points := JSON.Load(content)
            if (IsObject(points)) {
                clickPoints := points
            }
        }
    } catch e {
        ; 忽略错误
    }
}

; ================================================
Button30秒:
    GuiControl,, DurationMin, 0
    GuiControl,, DurationSec, 30
    UpdateDisplay()
return

Button1分钟:
    GuiControl,, DurationMin, 1
    GuiControl,, DurationSec, 0
    UpdateDisplay()
return

Button5分钟:
    GuiControl,, DurationMin, 5
    GuiControl,, DurationSec, 0
    UpdateDisplay()
return

Button10分钟:
    GuiControl,, DurationMin, 10
    GuiControl,, DurationSec, 0
    UpdateDisplay()
return

Button30分钟:
    GuiControl,, DurationMin, 30
    GuiControl,, DurationSec, 0
    UpdateDisplay()
return

; ================================================
Button100ms:
    GuiControl,, ClickInterval, 100
    UpdateDisplay()
return

Button200ms:
    GuiControl,, ClickInterval, 200
    UpdateDisplay()
return

Button500ms:
    GuiControl,, ClickInterval, 500
    UpdateDisplay()
return

Button1秒:
    GuiControl,, ClickInterval, 1000
    UpdateDisplay()
return

Button2秒:
    GuiControl,, ClickInterval, 2000
    UpdateDisplay()
return

; ================================================
StartClicking:
    if (clickPoints.Length() = 0) {
        MsgBox, 请先添加至少一个点击点位！`n按 F1 添加当前鼠标位置
        return
    }

    GuiControlGet, DurationMin,, DurationMin
    GuiControlGet, DurationSec,, DurationSec
    GuiControlGet, ClickInterval,, ClickInterval

    if (DurationMin = "")
        DurationMin := 0
    if (DurationSec = "")
        DurationSec := 0
    if (ClickInterval = "")
        ClickInterval := 500

    isRunning := true
    totalClicks := 0
    startTime := A_TickCount

    maxDuration := DurationMin * 60 + DurationSec
    maxClicks := Floor(maxDuration / (ClickInterval / 1000))

    GuiControl,, StatusText, 🔄 点击中...
    GuiControl, Disable, StartBtn
    GuiControl, Enable, StopBtn

    SetTimer, UpdateTimer, 100

    ; 启动点击线程
    SetTimer, ClickWorker, % ClickInterval
return

; ================================================
ClickWorker:
    if (!isRunning) {
        SetTimer, ClickWorker, Off
        return
    }

    ; 检查是否超时
    elapsed := (A_TickCount - startTime) / 1000
    maxDuration := DurationMin * 60 + DurationSec
    if (elapsed >= maxDuration) {
        GoSub, StopClicking
        return
    }

    ; 执行点击
    for i, point in clickPoints {
        if (!isRunning)
            break
        Click, % point.x, % point.y, 0
        Sleep, 50
    }

    totalClicks++
    GuiControl,, ClickCount, 已点击: %totalClicks% 次
return

; ================================================
UpdateTimer:
    if (!isRunning) {
        SetTimer, UpdateTimer, Off
        return
    }

    elapsed := (A_TickCount - startTime) / 1000
    maxDuration := DurationMin * 60 + DurationSec
    remaining := maxDuration - elapsed

    if (remaining < 0)
        remaining := 0

    mins := Floor(remaining / 60)
    secs := Mod(Floor(remaining), 60)
    
    GuiControl,, RemainingTime, 剩余: %mins%02d:%secs%02d
return

; ================================================
StopClicking:
    isRunning := false
    GuiControl,, StatusText, ⏸️ 已停止 (%totalClicks% 次)
    GuiControl, Enable, StartBtn
    GuiControl, Disable, StopBtn
    SetTimer, ClickWorker, Off
    SetTimer, UpdateTimer, Off
return

; ================================================
ExitApp:
    ExitApp

; ================================================
; 简单的 JSON 解析 (来自 AHK 社区)
class JSON {
    static Load(jsonString) {
        result := []
        pos := 1
        jsonString := Trim(jsonString)
        
        if (SubStr(jsonString, 1, 1) = "[") {
            ; 数组
            pos := 2
            while (pos <= StrLen(jsonString)) {
                ch := SubStr(jsonString, pos, 1)
                if (ch = "]")
                    break
                if (ch = ",") {
                    pos++
                    continue
                }
                if (ch = "{") {
                    obj := JSON.ParseObject(jsonString, pos)
                    result.Push(obj)
                }
            }
        }
        return result
    }

    static ParseObject(jsonString, ByRef pos) {
        obj := {}
        pos++ ; skip {
        while (pos <= StrLen(jsonString)) {
            ch := SubStr(jsonString, pos, 1)
            if (ch = "}")
                break
            
            if (ch = ",") {
                pos++
                continue
            }
            
            ; 读取键
            while (ch != """") {
                pos++
                ch := SubStr(jsonString, pos, 1)
            }
            pos++
            key := ""
            while (pos <= StrLen(jsonString)) {
                ch := SubStr(jsonString, pos, 1)
                if (ch = """")
                    break
                key .= ch
                pos++
            }
            pos++ ; skip "
            
            ; 跳过 :
            while (SubStr(jsonString, pos, 1) != ":") {
                pos++
            }
            pos++
            
            ; 读取值
            ch := SubStr(jsonString, pos, 1)
            if (ch = """") {
                ; 字符串
                pos++
                val := ""
                while (pos <= StrLen(jsonString)) {
                    ch := SubStr(jsonString, pos, 1)
                    if (ch = """")
                        break
                    val .= ch
                    pos++
                }
                pos++
            } else if (ch = "{") {
                val := JSON.ParseObject(jsonString, pos)
            } else {
                ; 数字
                val := ""
                while (pos <= StrLen(jsonString)) {
                    ch := SubStr(jsonString, pos, 1)
                    if (ch = "," or ch = "}" or ch = " " or ch = "`n" or ch = "`r") {
                        if (ch != " " and ch != "`n" and ch != "`r")
                            pos--
                        break
                    }
                    val .= ch
                    pos++
                }
                val := val + 0
            }
            
            obj[key] := val
            pos++
        }
        return obj
    }
}
