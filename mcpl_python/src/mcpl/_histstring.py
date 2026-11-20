
################################################################################
##                                                                            ##
##  This file is part of MCPL (see https://mctools.github.io/mcpl/)           ##
##                                                                            ##
##  Copyright 2015-2026 MCPL developers.                                      ##
##                                                                            ##
##  Licensed under the Apache License, Version 2.0 (the "License");           ##
##  you may not use this file except in compliance with the License.          ##
##  You may obtain a copy of the License at                                   ##
##                                                                            ##
##      http://www.apache.org/licenses/LICENSE-2.0                            ##
##                                                                            ##
##  Unless required by applicable law or agreed to in writing, software       ##
##  distributed under the License is distributed on an "AS IS" BASIS,         ##
##  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  ##
##  See the License for the specific language governing permissions and       ##
##  limitations under the License.                                            ##
##                                                                            ##
################################################################################

#Histogram strings, as in mcpltool -H, like "ekin/MeV;logx;bins=50". The
#option display_edit is last, and its value is all of the rest.

__all__ = []

import math

from ._common import MCPLError
from ._exprcore import _dimstr, _expr_unit_hints
from ._exprplot import _range_value
from ._exprunits import _dim_unknown
from ._numpy import np

#Options of histogram strings ("EXPR;logx;bins=50"), as NAME=VALUE, with the
#kinds of their values (bool: 1 or 0, auto: also auto):
_hist_options = { 'bins' : 'bins', 'range' : 'range', 'xrange' : 'range',
                  'yrange' : 'range', 'logx' : 'auto', 'logy' : 'auto', 'logz' : 'bool',
                  'lethargy' : 'bool', 'display_by' : 'expr',
                  'bar' : 'count', 'unweighted' : 'bool', 'print' : 'bool',
                  'points' : 'count', 'equal' : 'bool', 'display_only' : 'pick' }
#The values of the options given without a value (as "logy" or "bar"):
_hist_implied = { 'logx' : '1', 'logy' : '1', 'logz' : '1', 'lethargy' : '1', 'unweighted' : '1',
                  'print' : '1', 'bar' : 'auto', 'equal' : '1' }
#(words for booleans, which are written 1 or 0):
_bool_words = ( 'true', 'false', 'on', 'off', 'yes', 'no' )

def _hist_bool( name, value, text, auto = False ):
    if value in ( '1', '0' ):
        return value == '1'
    if auto and value == 'auto':
        return 'auto'
    if value.lower() in _bool_words:
        raise MCPLError(f'Histogram options which are on or off are given as 1 or 0'
                        f' (not "{value}"), like {name}=1, in "{text}"')
    allowed = '1, 0, or auto' if auto else '1 or 0'
    raise MCPLError(f'Histogram option "{name}" must be {allowed} (not "{value}"),'
                    f' in "{text}"')

def _hist_count( name, value, text ):
    if value == 'auto':
        return None
    if name == 'bar' and value == '0':
        return False
    if value.isdigit() and int(value) >= 2:
        return int(value)
    off = ', or 0' if name == 'bar' else ''
    raise MCPLError(f'Histogram option "{name}" must be a number of at least 2 or auto{off}'
                    f' (not "{value}"), in "{text}"')

def _hist_defaults( exprs ):
    return { 'exprs' : list(exprs), 'bins' : None, 'range' : None, 'xrange' : None,
             'yrange' : None, 'logx' : False, 'logy' : None, 'logz' : None, 'lethargy' : False,
             'display_by' : None, 'unweighted' : False, 'print' : False,
             'bar' : False, 'points' : None, 'equal' : False, 'display_only' : None }

def _parse_hist( text ):
    from ._exprcore import _check_chars
    _check_chars(text,'histogram')
    exprs = _hist_exprs(text)
    opts = _hist_parts(text)[1]
    if len(exprs) > 3 or not all(exprs):
        raise MCPLError(f'Histograms are of an expression, or two expressions'
                        f' separated by ":" for 2D histograms (or three for 3D plots),'
                        f' in "{text}"')
    res = _hist_defaults(exprs)
    seen = set()
    for name, value in opts:
        eq = value is not None
        if name not in _hist_options:
            raise MCPLError(f'Unknown histogram option "{name}" in "{text}"'
                            ' (the options are: ' + ', '.join(_hist_options) + ')')
        if name in seen:
            raise MCPLError(f'Histogram option "{name}" given more than once'
                            f' in "{text}"')
        seen.add(name)
        kind = _hist_options[name]
        if not eq and name in _hist_implied:
            value = _hist_implied[name]
        elif not ( eq and value ):
            raise MCPLError(f'Histogram option "{name}" needs a value, like {name}=...,'
                            f' in "{text}"')
        if kind in ( 'bool', 'auto' ):
            res[name] = _hist_bool(name,value,text,auto = kind == 'auto')
        elif kind == 'count':
            v = _hist_count(name,value,text)
            #(bar=auto is given as True):
            res[name] = True if ( name == 'bar' and v is None ) else v
        elif name == 'bins':
            nb = [ e.strip() for e in value.split(',') ]
            if ( len(nb) > len(exprs) or not all( e.isdigit() and int(e) > 0
                                                  for e in nb ) ):
                raise MCPLError(f'bins must be a positive integer (or two'
                                f' for 2D histograms, like bins=50,40) in "{text}"')
            res['bins'] = int(nb[0]) if len(nb) == 1 else tuple( int(e) for e in nb )
        elif name in ('range','xrange','yrange'):
            _check_range_option(name,len(exprs),text)
            res[name] = _as_range(value,name,text)
        elif name == 'display_only':
            _display_only_condition(value,text)
            res['display_only'] = value
        else:
            res['display_by'] = value
    _check_hist_options(res,text)
    return res

def _check_range_option( name, nexprs, text ):
    if nexprs == 3:
        raise MCPLError(f'Histogram option "{name}" can not be used for 3D plots,'
                        f' in "{text}"')
    if ( name == 'range' ) != ( nexprs == 1 ):
        use = 'range' if nexprs == 1 else 'xrange and yrange'
        raise MCPLError(f'Histogram option "{name}" can only be used for'
                        f' {"2D" if nexprs == 1 else "1D"} histograms'
                        f' (use {use}), in "{text}"')

def _bins_arg( bins, nexprs ):
    if bins is None:
        return None
    nb = list(bins) if isinstance(bins,( tuple, list )) else [ bins ]
    if not ( 0 < len(nb) <= nexprs
             and all( isinstance(e,(int,np.integer)) and not isinstance(e,bool)
                      and e > 0 for e in nb ) ):
        raise MCPLError('The histogram argument bins must be a positive integer (or two'
                        f' for 2D histograms, like bins=(50,40)), not {bins!r}')
    nb = [ int(e) for e in nb ]
    return nb[0] if len(nb) == 1 else tuple(nb)

#The values of display_by for one curve of all particles (1 has one value):
_single = ( 'single', '1' )

def _display_by( o ):
    value = o['display_by']
    if value in _single:
        return None
    if value is not None:
        return value
    return 'pdgcode' if len(o['exprs']) != 2 and o['bar'] is False else None


def _display_only_condition( value, text = None ):
    from ._expressions import ParticleFilter
    from ._particles import _particle_names
    cond = f'pdgcode == {value}' if value in _particle_names else value
    try:
        ParticleFilter(cond)
    except MCPLError as e:
        where = f', in "{text}"' if text else ''
        raise MCPLError(f'Histogram option "display_only" must be a condition as in picks'
                        f' or a particle type (like display_only=ekin > 1MeV or'
                        f' display_only=neutron){where}: {e}') from None
    return cond

def _auto_logx( lo, hi ):
    return bool( lo > 0 and hi > 100 * lo )

def _check_hist_options( o, text ):
    if len(o['exprs']) == 2:
        for name in ('lethargy','display_by','bar'):
            if o[name] and o[name] not in _single:
                raise MCPLError(f'Histogram option "{name}" can not be used'
                                f' for 2D histograms, in "{text}"')
        if o['equal'] and ( o['logx'] or o['logy'] ):
            raise MCPLError('Histogram option "equal" (equal scales of the axes) can not'
                            f' be used with logarithmic axes, in "{text}"')
    if len(o['exprs']) == 3:
        for name in ('logx','logy','lethargy','bar','bins'):
            if o[name]:
                raise MCPLError(f'Histogram option "{name}" can not be used'
                                f' for 3D plots, in "{text}"')
    elif o['points'] is not None:
        raise MCPLError(f'Histogram option "points" can only be used for 3D plots'
                        f' (of three expressions), in "{text}"')
    if o['bar'] is not False:
        for name in ('bins','range','logx','lethargy','display_by'):
            if o[name] and o[name] not in _single:
                hint = ' (logy=1 gives a logarithmic scale of the bars)' if name == 'logx' else ''
                raise MCPLError(f'Histogram option "{name}" can not be used for bar'
                                f' charts{hint}, in "{text}"')
    if o['equal'] and len(o['exprs']) != 2:
        raise MCPLError(f'Histogram option "equal" (equal scales of the axes) can only'
                        f' be used for 2D histograms, in "{text}"')
    if o['logz'] is not None and len(o['exprs']) != 2:
        raise MCPLError(f'Histogram option "logz" (the colour scale) can only be used'
                        f' for 2D histograms, in "{text}"')

class _Range:
    #lo and hi in the units of MCPL; dim None for values without units.
    def __init__( self, lo, hi, dim ):
        self.lo, self.hi, self.dim = lo, hi, dim

def _as_range( rng, name = 'range', text = None ):
    if rng is None or isinstance(rng,_Range):
        return rng
    where = f', in "{text}"' if text else ''
    parts = rng.split(':') if isinstance(rng,str) else list(rng)
    try:
        if len(parts) != 2:
            raise ValueError
        values = [ _range_value(e) if isinstance(e,str) else ( float(e), None ) for e in parts ]
    except ( ValueError, TypeError, MCPLError ):
        values = None
    if values is not None:
        ( lo, dlo ), ( hi, dhi ) = values
        #(a plain 0 needs no units):
        dlo, dhi = ( dlo or ( dhi if lo == 0 else None ) ), ( dhi or ( dlo if hi == 0 else None ) )
    if ( values is None or dlo != dhi or not lo < hi
         or not ( math.isfinite(lo) and math.isfinite(hi) ) ):
        raise MCPLError(f'The {name} must be given as {name}=LOW:HIGH with LOW < HIGH'
                        f' (with units if the expression has units, as in {name}=0cm:10cm){where}')
    return _Range(lo,hi,dlo)

def _check_range( rng, vals, name ):
    if rng is None or rng.dim == vals.dim or vals.dim == _dim_unknown:
        return
    if rng.dim is None:
        unit = _expr_unit_hints.get(vals.dim)
        example = f', e.g. {name}=0{unit}:10{unit}' if unit else ''
        raise MCPLError(f'The {name} of "{vals.expression}" must be given with units, as'
                        f' it has units ({_dimstr(vals.dim)}){example}')
    if vals.dim is None:
        raise MCPLError(f'The {name} of "{vals.expression}" must be given without units,'
                        ' as it has none')
    raise MCPLError(f'The {name} of "{vals.expression}" ({_dimstr(vals.dim)}) has'
                    f' other units ({_dimstr(rng.dim)})')


def _hist_parts( text ):
    parts = [ e.strip() for e in text.split(';') ]
    opts = []
    for opt in parts[1:]:
        if opt:
            name, eq, value = ( e.strip() for e in opt.partition('=') )
            opts.append( ( name, value if eq else None ) )
    return parts[0], opts

def _hist_exprs( text ):
    return [ e.strip() for e in _hist_parts(text)[0].split(':') ]



def _hist_with_args( expression, given ):
    o = _parse_hist(expression) if isinstance(expression,str) else _hist_defaults([ expression ])
    for name, v in given.items():
        if v is None or v is False:
            continue
        if o[name] not in ( None, False ):
            raise MCPLError(f'The histogram option {name} can not be given'
                            ' both as an argument and in the expression'
                            f' "{expression}"')
        if name == 'bar' and not ( v is True or ( type(v) is int and v >= 2 ) ):
            raise MCPLError('The histogram argument bar must be True or a number of at least 2'
                            f' (not {v!r})')
        if name == 'display_only':
            _display_only_condition(v)
        if name == 'bins':
            v = _bins_arg(v,len(o['exprs']))
        if name == 'range':
            _check_range_option(name,len(o['exprs']),expression)
            v = _as_range(v)
        o[name] = v
    _check_hist_options(o,expression)
    return o
