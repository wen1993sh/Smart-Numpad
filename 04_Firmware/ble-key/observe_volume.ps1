param([int]$Seconds=0)
if (-not ('NumpadMeter' -as [type])) {
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class NumpadMeter {
 [ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class Enumerator {}
 [ComImport, Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
 interface Devices {
  void Skip();
  void GetDefaultAudioEndpoint(int flow,int role,out Endpoint device);
 }
 [ComImport,Guid("D666063F-1587-4E43-81F1-B948E807363F"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
 interface Endpoint { void Activate(ref Guid id,int ctx,IntPtr parameters,[MarshalAs(UnmanagedType.IUnknown)]out object obj); }
 [ComImport,Guid("5CDF2C82-841E-4546-9722-0CF74078229A"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
 interface Volume {
  void Slot1(); void Slot2(); void Slot3(); void Slot4(); void Slot5(); void Slot6();
  void GetMasterVolumeLevelScalar(out float value);
 }
 static Volume volume;
 public static int Read(){
  if(volume==null){
   Endpoint dev; object v; Guid id=typeof(Volume).GUID;
   ((Devices)new Enumerator()).GetDefaultAudioEndpoint(0,1,out dev);
   dev.Activate(ref id,23,IntPtr.Zero,out v);
   volume=(Volume)v;
  }
  float value;volume.GetMasterVolumeLevelScalar(out value);
  return (int)Math.Round(value*100);
 }
}
"@
}
$end=(Get-Date).AddSeconds($Seconds)
$prev=-1
do {
    $current=[NumpadMeter]::Read()
    if ($current -ne $prev) { Write-Output "$(Get-Date -Format HH:mm:ss.fff) $current%"; $prev=$current }
    if ($Seconds) { Start-Sleep -Milliseconds 50 }
} while ((Get-Date) -lt $end)
