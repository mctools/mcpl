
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

import math
import pathlib

import mcpldev as mcpl
import numpy as np
from MCPLTestUtils.loadlib import getlib

lib = getlib('fileops')


def write_file(path, *, nparticles=3, userdata=False):
    out = mcpl.MCPLOutFile(
        path,
        allow_overwrite=True,
        sourcename='updatestatsum_test',
        comments=['before comment', 'after comment'],
        blobs={'meta': b'\x01\x02\x03\x04'},
        stat_sum={'initial_ray_count': None, 'other': 42.5},
    )
    if userdata:
        out.enable_userdata('tag:uint8')
    if nparticles:
        kw = {'userdata': {'tag': np.arange(nparticles, dtype=np.uint8)}} if userdata else {}
        out.add_particles(
            pdgcode=np.full(nparticles, 2112, dtype=np.int32),
            ekin=np.linspace(1.0, 3.0, nparticles),
            weight=1.5,
            direction=(0.0, 0.0, 1.0),
            **kw,
        )
    out.close()


def update_c(path, key, value):
    print(f'  C      {key}={value!r}: {lib.mcpltest_update_stat_sum(str(path), key, value)}')


def update_py(path, key, value, **kw):
    try:
        mcpl.update_stat_sum(path, key, value, **kw)
        res = 'ok'
    except mcpl.MCPLError as e:
        res = f'error: {e}'
    extra = ''.join(f' {k}={v}' for k, v in kw.items())
    print(f'  Python {key}={value!r}{extra}: {res}')


def show(path, userdata=False):
    #The stat:sum values, and a check that nothing else changed:
    with mcpl.MCPLFile(path) as f:
        assert f.blobs == {'meta': b'\x01\x02\x03\x04'}
        non_ss = [c for c in f.comments if not c.startswith('stat:sum:')]
        assert non_ss == ['before comment', 'after comment']
        if f.nparticles:
            b = next(iter(f.particle_blocks))
            assert np.all(b.pdgcode == 2112)
            assert np.allclose(b.ekin, np.linspace(1.0, 3.0, f.nparticles))
            assert np.allclose(b.weight, 1.5)
            if userdata:
                assert np.array_equal(b.userdata['tag'], np.arange(f.nparticles, dtype=np.uint8))
        print(f'    -> stat_sum: {dict(f.stat_sum)} ({f.nparticles} particles)')


def main():
    # C and Python give byte-for-byte identical files (MCPL-3 and MCPL-4):
    for userdata in (False, True):
        suffix = 'v4' if userdata else 'v3'
        print(f'---- File with {"userdata (MCPL-4)" if userdata else "no userdata (MCPL-3)"}')
        fc = pathlib.Path(f'upd_c_{suffix}.mcpl')
        fp = pathlib.Path(f'upd_py_{suffix}.mcpl')
        write_file(fc, userdata=userdata)
        write_file(fp, userdata=userdata)
        before = fp.read_bytes()
        update_py(fp, 'initial_ray_count', 12345.0, dry_run=True)
        assert fp.read_bytes() == before
        for key, val in [('initial_ray_count', 12345.0), ('other', -1.0),
                         ('other', 0.0), ('other', 1.7976931348623157e+308)]:
            update_c(fc, key, val)
            update_py(fp, key, val)
            assert fc.read_bytes() == fp.read_bytes()
            show(fp, userdata)
        update_py(fp, 'other', None)
        show(fp, userdata)

    print('---- File without particles')
    f0 = pathlib.Path('upd_empty.mcpl')
    write_file(f0, nparticles=0)
    update_c(f0, 'initial_ray_count', 99.0)
    show(f0)

    print('---- Errors')
    for which in (0, 1):
        print(f'  C      null {("filename", "key")[which]}:'
              f' {lib.mcpltest_update_stat_sum_nullarg(which)}')
    for path, key, val in [(f0, 'missing_key', 1.0),
                           ('does_not_exist.mcpl', 'other', 1.0),
                           (f0, 'other', -2.0), (f0, 'other', math.nan),
                           (f0, 'other', math.inf), (f0, 'other', -math.inf)]:
        update_c(path, key, val)
        update_py(path, key, val)
    fgz = pathlib.Path('upd_gz.mcpl.gz')
    write_file(fgz, nparticles=2)
    update_c(fgz, 'other', 1.0)
    update_py(fgz, 'other', 1.0)
    # The failed updates changed nothing:
    show(f0)


if __name__ == '__main__':
    main()
