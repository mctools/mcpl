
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

import pathlib
import sys

from MCPLExtraTestUtils.dirs import (
    core_test_data_dir,
    mcpl2phits_cmd,
    phits2mcpl_cmd,
)
from MCPLTestUtils import clib


def main():
    f = core_test_data_dir.joinpath('ref','reffile_1.mcpl')
    assert f.is_file()
    oslash = '\u00f8'
    o = pathlib.Path('.').joinpath(f'f{oslash}{oslash}',f'hell{oslash}.mcpl')
    o.parent.mkdir()
    o.write_bytes( f.read_bytes() )

    import subprocess
    print("Run mcpl2phits",flush=True)
    rv = subprocess.run( [ mcpl2phits_cmd,
                           f'f{oslash}{oslash}/hell{oslash}.mcpl',
                           f'f{oslash}{oslash}/hell{oslash}.dmp' ],
                         capture_output = True,
                         check = False )
    sys.stdout.buffer.write(rv.stdout)
    if rv.stderr:
        sys.stdout.buffer.write(rv.stderr)
    if rv.stderr or rv.returncode:
        raise SystemExit(1)

    oslash_b = oslash.encode('utf-8')
    fake_cfg_file_contents = (
        b"Bla bla dump blabla\nf%s%s bar."%(oslash_b,oslash_b)
    )
    fake_dumpsummary_file_contents = (
        b"Bla bla dump summary blabla\nf%s%s bar."%(oslash_b,oslash_b)
    )
    print( f"Size of fake_cfg_file: {len(fake_cfg_file_contents)} bytes" )
    print( "Size of fake_dumpsummary_file:"
           f" {len(fake_dumpsummary_file_contents)} bytes" )
    pathlib.Path('fake_cfg_file').write_bytes(fake_cfg_file_contents)
    pathlib.Path('fake_dumpsummary_file').write_bytes(fake_dumpsummary_file_contents)

    print("Run phits2mcpl",flush=True)
    rv = subprocess.run( [ phits2mcpl_cmd,
                           f'f{oslash}{oslash}/hell{oslash}.dmp',
                           f'f{oslash}{oslash}/hell{oslash}2.mcpl.gz',
                           '-c','fake_cfg_file',
                           '-s','fake_dumpsummary_file',
                          ],
                         capture_output = True,
                         check = False )
    sys.stdout.buffer.write(rv.stdout)
    if rv.stderr:
        sys.stdout.buffer.write(rv.stderr)
    if rv.stderr or rv.returncode:
        raise SystemExit(1)

    print("Run mcpltool",flush=True)
    name = f'f{oslash}{oslash}/hell{oslash}2.mcpl.gz'
    assert pathlib.Path(name).is_file()
    rv = subprocess.run( [ sys.executable, '-m', 'mcpldev', name ],
                         capture_output = True, check = False )
    sys.stdout.buffer.write(rv.stdout)
    if rv.stderr:
        sys.stdout.buffer.write(rv.stderr)
    if rv.stderr or rv.returncode:
        raise SystemExit(1)
    #The same with the C library:
    print('C library: same dump:', clib.dump(name) == rv.stdout.replace(b'\r\n',b'\n'))

    #Without polarisation, with the long and short forms of the option:
    sizes = []
    for opt in ('--nopol','-n'):
        out = f'nopol{opt.strip("-")}.dmp'
        rv = subprocess.run( [ mcpl2phits_cmd, opt, f, out ],
                             capture_output = True, check = False )
        if rv.stderr or rv.returncode:
            sys.stdout.buffer.write(rv.stdout+rv.stderr)
            raise SystemExit(1)
        sizes.append( pathlib.Path(out).stat().st_size )
    withpol = pathlib.Path(f'f{oslash}{oslash}/hell{oslash}.dmp').stat().st_size
    print( 'Without polarisation (--nopol and -n): same and smaller file:',
           sizes[0] == sizes[1] and sizes[0] < withpol )

    print("All ok",flush=True)

if __name__ == '__main__':
    main()
