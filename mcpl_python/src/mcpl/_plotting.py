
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

#Showing and saving figures (of _figures) with the plotting backends.

__all__ = []

from ._common import MCPLError, _basename
from ._figures import Figure
from ._plotregistry import _save_backend, _show_backend


def _as_list( figures ):
    return [ figures ] if isinstance(figures,Figure) else list(figures)

def show( figures, terminal = False, terminal_width = None, terminal_height = None,
          terminal_color = None ):
    _show_backend(terminal,terminal_width,terminal_height,
                  terminal_color).show(_as_list(figures))

def save( figures, filename, terminal_width = None, terminal_height = None,
          allow_overwrite = False ):
    import os
    figures = _as_list(figures)
    backend = _save_backend(filename,terminal_width,terminal_height)
    if not allow_overwrite:
        for fn in backend.output_filenames(filename,len(figures)):
            if os.path.lexists(fn):
                raise MCPLError(f'The output file "{_basename(fn)}" already exists')
    return backend.save(figures,filename)
