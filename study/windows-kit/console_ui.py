"""Small, ASCII-only console UI shared by setup and benchmark progress."""
import shutil
import sys
import time


class SaveSetup(Exception):
    """The user chose to leave setup and return later."""


def pause_setup(reason, launcher, notify=print):
    notify('\nSETUP PAUSED  |  '+reason)
    notify('Verified files and any usable partial download are saved locally.')
    notify('Restore the connection or fix the issue, then press Enter to resume.')
    notify('To exit and continue later, type S and press Enter. Reopen '+launcher+'.')
    while True:
        try:
            answer=input('[Enter] Resume   [S] Save and exit  > ').strip().casefold()
        except (EOFError,KeyboardInterrupt):
            raise SaveSetup() from None
        if answer in ('','r','resume','retry'):
            notify('Resuming setup...')
            return
        if answer in ('s','save','exit','q','quit'):
            raise SaveSetup()
        notify('Press Enter to resume or type S to save and exit.')


def format_bar(label,done,total,detail='',width=80):
    if total<=0 or not 0<=done<=total:
        raise ValueError('Invalid progress count')
    count=f'{done}/{total}' if total<100000 else f'{done/1048576:.1f}/{total/1048576:.1f} MiB'
    length=22 if width>=77 else 12
    filled=done*length//total
    bar='['+'#'*filled+'-'*(length-filled)+']'
    text=f'{label} {bar} {done*100//total:3d}%  {count}  {detail}'.rstrip()
    return text[:max(1,width-1)]


class Progress:
    """Overwrite one console line, or use periodic lines for redirected output."""
    def __init__(self):
        self.live=sys.stdout.isatty()
        self.last=0.0
        self.prev=None
        self.width=0

    def finish(self):
        if self.width:
            print(flush=True)
        self.width=0
        self.prev=None
        self.last=0

    def draw(self,label,done,total,detail='',force=False):
        stamp=time.monotonic()
        key=(label,total)
        if self.prev!=key:
            self.finish()
        if not force and self.prev==key and done!=total:
            if stamp-self.last < (0.15 if self.live else 3):return
        cols=shutil.get_terminal_size((100,24)).columns if self.live else 130
        text=format_bar(label,done,total,detail,cols)
        if self.live:
            print('\r'+text.ljust(min(cols-1,self.width)),end='',flush=True)
            self.width=len(text)
        else:
            print(text,flush=True)
        self.last=stamp
        self.prev=key
        if done==total:
            self.finish()
