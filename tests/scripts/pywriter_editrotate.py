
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


# Edits of output files without polarisation or userflags: rotations are
# allowed (zero polarisation stays zero), but explicit changes of the
# polarisation or userflags are refused.

import mcpldev as mcpl

for i, edit in enumerate(( 'rotate_z(90deg)', 'rotate_around((0,0,1),90deg)',
                           'x += 1cm', 'polx = 0.5', 'swap(polx,poly)',
                           'userflags = 3' )):
    fn = f'out{i}.mcpl'
    try:
        with mcpl.MCPLOutFile(fn, edit = edit) as f:
            f.add_particle(ekin=1.0, ux=1.0, uy=0.0, uz=0.0, weight=1.0)
    except mcpl.MCPLError as e:
        print(f'{edit!r}: MCPLError: {e}')
        continue
    with mcpl.MCPLFile(fn) as f:
        p = next(iter(f.particles))
        print(f'{edit!r}: x={p.x:g} direction=({p.ux:.3g},{p.uy:.3g},{p.uz:.3g})'
              f' polarisation=({p.polx:g},{p.poly:g},{p.polz:g})')
