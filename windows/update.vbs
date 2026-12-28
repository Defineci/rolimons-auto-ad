' Rolimons Auto Ad - runs update.cmd from this script's own folder without showing a window.
' Started by the scheduled task "RolimonsAutoAdUpdate":  wscript //B update.vbs
Option Explicit
Dim fso, shell, folder
Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
folder = fso.GetParentFolderName(WScript.ScriptFullName)
WScript.Quit shell.Run("""" & folder & "\update.cmd""", 0, True)
