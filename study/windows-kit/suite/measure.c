// Windows x64 process accounting. argv[1] is a command line quoted by list2cmdline.
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0A00
// Windows 10/11 expose GetProcessMemoryInfo as K32GetProcessMemoryInfo in Kernel32.
#define PSAPI_VERSION 2
#include <windows.h>
#include <psapi.h>
#include <stdio.h>
#include <stdint.h>
#include <wchar.h>

static int failed(const char *operation) {
    DWORD code=GetLastError();
    fprintf(stderr,"\n%s failed with Windows error %lu\n",operation,code);
    return 125;
}
int wmain(int argc, wchar_t **argv) {
    if(argc!=2)return 2;
    SetErrorMode(SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX | SEM_NOOPENFILEERRORBOX);
    HANDLE job=CreateJobObjectW(NULL,NULL);
    if(!job)return failed("CreateJobObject");
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limit={0};
    limit.BasicLimitInformation.LimitFlags=JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
    if(!SetInformationJobObject(job,JobObjectExtendedLimitInformation,&limit,sizeof(limit)))
        return failed("SetInformationJobObject");
    STARTUPINFOW si={0};
    si.cb=sizeof(si);
    si.dwFlags=STARTF_USESTDHANDLES;
    si.hStdInput=GetStdHandle(STD_INPUT_HANDLE);
    si.hStdOutput=GetStdHandle(STD_OUTPUT_HANDLE);
    si.hStdError=GetStdHandle(STD_ERROR_HANDLE);
    PROCESS_INFORMATION pi={0};
    LARGE_INTEGER start,end,freq;
    QueryPerformanceFrequency(&freq);
    QueryPerformanceCounter(&start);
    if(!CreateProcessW(NULL,argv[1],NULL,NULL,TRUE,CREATE_SUSPENDED,NULL,NULL,&si,&pi))
        return failed("CreateProcessW");
    if(!AssignProcessToJobObject(job,pi.hProcess)){
        int error=failed("AssignProcessToJobObject");
        TerminateProcess(pi.hProcess,125);
        return error;
    }
    if(ResumeThread(pi.hThread)==(DWORD)-1)return failed("ResumeThread");
    CloseHandle(pi.hThread);
    if(WaitForSingleObject(pi.hProcess,INFINITE)!=WAIT_OBJECT_0)return failed("WaitForSingleObject");
    QueryPerformanceCounter(&end);
    DWORD code=0;
    if(!GetExitCodeProcess(pi.hProcess,&code))return failed("GetExitCodeProcess");
    JOBOBJECT_BASIC_AND_IO_ACCOUNTING_INFORMATION stats={0};
    BOOL io=QueryInformationJobObject(job,JobObjectBasicAndIoAccountingInformation,&stats,sizeof(stats),NULL);
    if(!io)
        if(!QueryInformationJobObject(job,JobObjectBasicAccountingInformation,&stats.BasicInfo,sizeof(stats.BasicInfo),NULL))
            return failed("Job counters");
    if(!QueryInformationJobObject(job,JobObjectExtendedLimitInformation,&limit,sizeof(limit),NULL))
        return failed("Job memory");
    PROCESS_MEMORY_COUNTERS pm={0};
    pm.cb=sizeof(pm);
    SIZE_T peak_ws=GetProcessMemoryInfo(pi.hProcess,&pm,sizeof(pm)) ? pm.PeakWorkingSetSize : 0;
    CloseHandle(pi.hProcess);
    CloseHandle(job);
    if(code!=0){
        fprintf(stderr,"\nChild exit 0x%08lX\n",code);
        return 1;
    }
    const JOBOBJECT_BASIC_ACCOUNTING_INFORMATION *s=&stats.BasicInfo;
    long long wall=(long long)((end.QuadPart-start.QuadPart)*(1e9/freq.QuadPart)+0.5);
    fprintf(stderr,"\nMETRICS %lld %lld %lld %llu %llu %lu %lu %lld %lld\n",
        wall,s->TotalUserTime.QuadPart,s->TotalKernelTime.QuadPart,
        (unsigned long long)limit.PeakJobMemoryUsed,(unsigned long long)peak_ws,
        s->TotalPageFaultCount,s->TotalProcesses,io?(long long)stats.IoInfo.ReadTransferCount:-1,io?(long long)stats.IoInfo.WriteTransferCount:-1);
    return 0;
}
