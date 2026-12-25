"""Exact numerical inputs and signed intervals."""
from fractions import Fraction as F
from math import isfinite
import logging
from lagadha_logging import get_logger,emit
log=get_logger('validation')
def rational(value,name='value'):
    if isinstance(value,bool) or not isinstance(value,(int,str,float,F)):
        emit(log,logging.WARNING,'input.rejected',field=name,reason='not_rational')
        raise ValueError(f'{name} must be a finite rational number')
    try:
        if isinstance(value,float):
            if not isfinite(value):raise ValueError('nonfinite')
            return F(str(value))
        return F(value)
    except (ValueError,ZeroDivisionError,OverflowError) as exc:
        emit(log,logging.WARNING,'input.rejected',field=name,reason='invalid_rational')
        raise ValueError(f'{name} must be a finite rational number') from exc
def integer(value,name='index',minimum=None,maximum=None):
    if isinstance(value,bool) or not isinstance(value,int) or (minimum is not None and value<minimum) or (maximum is not None and value>maximum):
        emit(log,logging.WARNING,'input.rejected',field=name,reason='invalid_integer_range')
        raise ValueError(f'{name} must be an integer in the permitted range')
    return value
def interval(s,e):
    s,e=rational(s,'start'),rational(e,'end')
    if e<s:raise ValueError('end must be at or after start')
    return s,e
