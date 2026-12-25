"""Structured diagnostic logging. Do not log observational input values."""
import json,logging,os,sys,time
from datetime import datetime,timezone
from pathlib import Path
from contextlib import contextmanager
class JsonFormatter(logging.Formatter):
    def format(self,r):
        row={'timestamp':datetime.fromtimestamp(r.created,timezone.utc).isoformat(),'level':r.levelname,'logger':r.name,'event':r.getMessage()}
        if getattr(r,'fields',None): row['fields']=r.fields
        if r.exc_info: row['exception_type']=r.exc_info[0].__name__
        return json.dumps(row,ensure_ascii=False,default=str,allow_nan=False)
def get_logger(name): return logging.getLogger('lagadha.'+name)
def configure_logging(level=None,path=None):
    log=logging.getLogger('lagadha')
    level=(level or os.environ.get('LAGADHA_LOG_LEVEL','INFO')).upper()
    if level not in ('DEBUG','INFO','WARNING','ERROR','CRITICAL'):raise ValueError('invalid log level')
    path=path or os.environ.get('LAGADHA_LOG_FILE')
    for handler in list(log.handlers):
        log.removeHandler(handler);handler.close()
    log.setLevel(level);log.propagate=False
    h=logging.StreamHandler(sys.stderr);h.setFormatter(JsonFormatter());log.addHandler(h)
    if path:
        p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
        h=logging.FileHandler(p,encoding='utf-8');h.setFormatter(JsonFormatter());log.addHandler(h)
    return log
def emit(log,level,event,**fields):log.log(level,event,extra={'fields':fields})
@contextmanager
def stage(log,name):
    start=time.perf_counter()
    emit(log,logging.INFO,'stage.start',stage=name)
    try:yield
    except Exception as exc:
        emit(log,logging.ERROR,'stage.failed',stage=name,seconds=round(time.perf_counter()-start,3),error_type=type(exc).__name__)
        raise
    else:emit(log,logging.INFO,'stage.passed',stage=name,seconds=round(time.perf_counter()-start,3))
