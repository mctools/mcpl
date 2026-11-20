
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

#The interface which the plotting backends implement.

__all__ = []

import pathlib
from typing import ClassVar

from ._common import MCPLError


class PlotBackend:
    name = None
    formats: ClassVar[tuple] = ()
    requirement = None

    @classmethod
    def is_available( cls ):
        #(should not import any heavy modules)
        return True

    @classmethod
    def can_show( cls ):
        return True

    def resolution( self ):
        #None for no preference, else (nx,ny): the numbers of bins matching the
        #resolution of the plots (columns and rows of the text backends).
        return

    def show( self, figures ):
        raise NotImplementedError

    def save( self, figures, filename ):
        raise NotImplementedError

    def output_filenames( self, filename, n ):
        return numbered_filenames(filename,n)

    def check_format( self, filename ):
        ext = _extension(filename)
        if ext not in self.formats:
            raise MCPLError(f'The {self.name} plotting backend can not create'
                            f' .{ext} files (supported: '
                            + ', '.join(f'.{e}' for e in self.formats) + ')')
        return ext

def _extension( filename ):
    return pathlib.Path(filename).suffix.lower().lstrip('.')

def numbered_filenames( filename, n ):
    if n == 1:
        return [ filename ]
    p = pathlib.Path(filename)
    return [ str(p.with_name(f'{p.stem}_{i+1}{p.suffix}')) for i in range(n) ]
