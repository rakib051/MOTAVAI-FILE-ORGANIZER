Set WshShell = CreateObject("WScript.Shell")
Set objFSO = CreateObject("Scripting.FileSystemObject")

' Get the directory where this VBS file is located
strScriptPath = objFSO.GetParentFolderName(WScript.ScriptFullName)

' Check if EXE exists (for after build)
strExePath = strScriptPath & "\dist\MotaVai File Organizer.exe"
strPythonFile = strScriptPath & "\motavai_file_organizer.py"

If objFSO.FileExists(strExePath) Then
    ' EXE exists - use it (no window)
    WshShell.Run chr(34) & strExePath & chr(34), 0, False
ElseIf objFSO.FileExists(strPythonFile) Then
    ' Python file exists - use pythonw (no window)
    WshShell.Run "pythonw """ & strPythonFile & """", 0, False
Else
    ' Nothing found - show error
    MsgBox "MotaVai File Organizer not found!" & vbCrLf & vbCrLf & _
           "Please ensure either:" & vbCrLf & _
           "1. EXE is in dist\ folder" & vbCrLf & _
           "2. Python file exists in current folder", _
           vbCritical, "MotaVai File Organizer"
End If

Set objFSO = Nothing
Set WshShell = Nothing
