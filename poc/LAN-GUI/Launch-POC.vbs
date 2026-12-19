Set sh=CreateObject("WScript.Shell")
Set fs=CreateObject("Scripting.FileSystemObject")
dir=fs.GetParentFolderName(WScript.ScriptFullName)
cmd="powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File """ & dir & "\Lovense-LAN-POC.ps1"""
sh.Run cmd,0,False
