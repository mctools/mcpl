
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

#Choosing the plotting backend which shows or saves figures.

__all__ = []

import contextlib
import importlib

from ._common import MCPLError
from ._plotbackend import _extension

#The backends, as the modules implementing them (loaded when needed, with the
#name of the class after a colon if it is not Backend), including the backend
#for unit tests:
_registry = { 'matplotlib' : '_plotbackend_mpl',
              'unicode' : '_plotbackend_text:UnicodeBackend',
              'ascii' : '_plotbackend_text:AsciiBackend',
              'test' : '_plotbackend_test' }
#Backend used instead of the others (see _forced_backend):
_forced = None

def _backend_class( name ):
    modname, _, clsname = _registry[name].partition(':')
    mod = importlib.import_module(f'.{modname}',__package__)
    return getattr(mod,clsname or 'Backend')

@contextlib.contextmanager
def _forced_backend( name ):
    global _forced
    old, _forced = _forced, name
    try:
        yield
    finally:
        _forced = old

def _create( cls, width = None, height = None, color = None ):
    opts = { k : v for k, v in ( ('width',width), ('height',height), ('color',color) )
             if v is not None }
    return cls(**opts)

def _show_backend( terminal = False, width = None, height = None, color = None,
                   hint = '' ):
    if not ( terminal is True or terminal is False or terminal == 'ascii' ):
        raise MCPLError(f'terminal must be True, False, or "ascii" (not {terminal!r})')
    if not terminal:
        for name, v in ( ('width',width), ('height',height), ('color',color) ):
            if v is not None:
                raise MCPLError(f'terminal_{name} can only be used with terminal=True')
    if _forced is not None:
        return _create(_backend_class(_forced),width,height,color)
    if not terminal:
        cls = _backend_class('matplotlib')
        if not cls.is_available():
            raise MCPLError('Plots can not be shown in a window, since matplotlib'
                            ' is not installed.' + hint)
        if not cls.can_show():
            raise MCPLError('Plots can not be shown in a window here (is there no'
                            ' display?).' + hint)
        return cls()
    cls = _backend_class('unicode')
    if terminal == 'ascii' or not cls.can_show():
        cls = _backend_class('ascii')
    return _create(cls,width,height,color)

#The formats of saved plots, and the backends creating them:
_save_formats = { 'pdf' : 'matplotlib', 'png' : 'matplotlib', 'svg' : 'matplotlib',
                  'txt' : 'unicode' }

def _save_backend( filename, width = None, height = None ):
    ext = _extension(filename)
    if ext not in _save_formats:
        what = ( f'The file name {filename} has no extension' if not ext else
                 f'Plots can not be saved as .{ext} files' )
        exts = [ f'.{e}' for e in _save_formats ]
        raise MCPLError(f'{what} (the extension gives the format of the plots: '
                        + ', '.join(exts[:-1]) + f', or {exts[-1]})')
    name = _save_formats[ext]
    if name != 'unicode':
        for n, v in ( ('width',width), ('height',height) ):
            if v is not None:
                raise MCPLError(f'terminal_{n} can only be used for plots in the'
                                ' terminal or in .txt files')
    if _forced is not None:
        return _create(_backend_class(_forced),width,height)
    cls = _backend_class(name)
    if not cls.is_available():
        raise MCPLError(f'Plots can not be saved as .{ext} files, since'
                        f' {cls.requirement} is not installed')
    return _create(cls,width,height)

def _resolution( terminal = False, width = None, height = None ):
    return _show_backend(terminal,width,height).resolution()
