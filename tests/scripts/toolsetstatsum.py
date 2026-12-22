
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


# NEEDS: numpy

# Test of mcpltool --set-stat-sum KEY=VALUE FILE, which changes stat:sum values
# in place.

import pathlib

import mcpldev as mcpl
from MCPLTestUtils.toolcheck_common import cmd


def write_file(path):
    with mcpl.MCPLOutFile(path, allow_overwrite = True,
                          stat_sum = {'a': None, 'b': 42.5}) as out:
        out.add_particles(pdgcode = [2112, 22], ekin = [1.0, 2.0],
                          direction = (0.0, 0.0, 1.0), weight = 1.0)


def show(path):
    with mcpl.MCPLFile(path) as f:
        print(f'  -> stat_sum: {dict(f.stat_sum)}')


def main():
    f = pathlib.Path('ss.mcpl')
    write_file(f)
    show(f)
    cmd('--set-stat-sum', 'a=12345', f)
    show(f)
    cmd('--set-stat-sum', 'a=-1', '--set-stat-sum', 'b=0', f)
    show(f)
    cmd('--set-stat-sum=b=1.7976931348623157e+308', f)
    show(f)

    # A dry run, and changes of which one is wrong, change nothing:
    before = f.read_bytes()
    cmd('-d', '--set-stat-sum', 'a=7', f)
    cmd('--set-stat-sum', 'a=5', '--set-stat-sum', 'missing=1', f, fail = True)
    assert f.read_bytes() == before

    # Errors:
    for value in ('a', 'a=', '=5', 'a=abc', 'a=-2', 'a=nan', 'a=inf'):
        cmd('--set-stat-sum', value, f, fail = True)
    cmd('--set-stat-sum', 'a=1', f, f, fail = True)
    cmd('--set-stat-sum', 'a=1', fail = True)
    cmd('--set-stat-sum', 'a=1', '-l5', f, fail = True)
    cmd('--set-stat-sum', 'a=1', '--repair', f, fail = True)
    cmd('--set-stat-sum', 'a=1', 'nosuchfile.mcpl', fail = True)
    fgz = pathlib.Path('ssgz.mcpl')
    write_file(fgz)
    mcpl.gzip_file(fgz)
    fgz = pathlib.Path('ssgz.mcpl.gz')
    cmd('--set-stat-sum', 'a=1', fgz, fail = True)
    assert f.read_bytes() == before
    show(f)


if __name__ == '__main__':
    main()
