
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


# In-place merges (C and Python) into a file which was not closed properly and
# ends with a partially written particle, with a second file without particles:
# the result must be readable, without the partial particle.

import struct
from pathlib import Path

import mcpldev as mcpl
from MCPLTestUtils.loadlib import getlib

lib = getlib('fileops')

def create( fn, nparticles, partial ):
    Path(fn).unlink(missing_ok=True)
    with mcpl.MCPLOutFile(fn, stat_sum={'nhist':10.0}) as f:
        for i in range(nparticles):
            f.add_particle(ekin=1.0+i, ux=0.0, uy=0.0, uz=1.0, weight=1.0)
    if partial:
        #Make it look like a file which was not closed properly, ending with an
        #incomplete particle:
        data = bytearray(Path(fn).read_bytes())
        data[8:16] = struct.pack('<Q',0)
        Path(fn).write_bytes(bytes(data) + b'\x01\x02\x03\x04\x05')

def show( fn ):
    with mcpl.MCPLFile(fn) as f:
        print(f'  {fn}: {f.nparticles} particles, ekin {next(iter(f.particle_blocks)).ekin.tolist()},'
              f' stat:sum {f.stat_sum}')

for impl in ('C','Python'):
    for np2 in (0,2):
        print(f'---- {impl}, file2 with {np2} particles:', flush=True)
        create('f1.mcpl',3,partial=True)
        create('f2.mcpl',np2,partial=False)
        if impl == 'C':
            print(f'  merge: {lib.mcpltest_merge_inplace("f1.mcpl","f2.mcpl")}', flush=True)
        else:
            mcpl.merge_inplace('f1.mcpl','f2.mcpl')
        show('f1.mcpl')
