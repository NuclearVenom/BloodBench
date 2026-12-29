"""Local Windows metadata. No serial numbers, account names or network information."""
import ctypes as c
from ctypes import wintypes as w
import os,sys,winreg
k=c.WinDLL('kernel32',use_last_error=True)
mask=c.c_size_t
class Power(c.Structure):
    _fields_=[('ac',w.BYTE),('status',w.BYTE),('battery',w.BYTE),('saver',w.BYTE),
              ('remaining',w.DWORD),('duration',w.DWORD)]
class Memory(c.Structure):
    _fields_=[('length',w.DWORD),('load',w.DWORD)]+[(n,c.c_uint64) for n in ('phys','avail','pf','apf','vm','avm','extra')]
def ensure(v):
    if not v:raise c.WinError(c.get_last_error())
def allowed():
    a,b=mask(),mask()
    ensure(k.GetProcessAffinityMask(w.HANDLE(-1),c.byref(a),c.byref(b)))
    return [i for i in range(64) if (a.value>>i)&1]
def pin():
    ids=allowed()[-4:]
    if len(ids)!=4:raise RuntimeError('At least four available logical processors are required.')
    ensure(k.SetProcessAffinityMask(w.HANDLE(-1),mask(sum(1<<i for i in ids))))
    if allowed()!=ids:raise RuntimeError('Could not verify CPU affinity')
def snapshot():
    p=Power();m=Memory();m.length=c.sizeof(m)
    ensure(k.GlobalMemoryStatusEx(c.byref(m)))
    ok=k.GetSystemPowerStatus(c.byref(p))
    return dict(affinity=allowed(),cpu_count=os.cpu_count(),ram_bytes=m.phys,available_bytes=m.avail,
        ac_online=p.ac if ok and p.ac!=255 else None,battery_percent=p.battery if ok and p.battery<=100 else None,
        battery_saver=p.saver if ok else None)
def describe():
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'HARDWARE\DESCRIPTION\System\CentralProcessor\0') as key:
        cpu=winreg.QueryValueEx(key,'ProcessorNameString')[0].strip()
    v=sys.getwindowsversion()
    return dict(os='Windows',build=v.build,platform_version=list(v.platform_version),cpu=cpu,
        target='x86_64-pc-windows-msvc',architecture=os.getenv('PROCESSOR_ARCHITECTURE'),**snapshot())
