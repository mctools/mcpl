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

lib = getlib('updatestatsum')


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


def expect_mcpl_error(fn, desc):
    try:
        fn()
    except mcpl.MCPLError:
        return
    raise AssertionError(f'Expected MCPLError for: {desc}')


def check_file_contents(path, expected_stats, expected_np, userdata=False):
    with mcpl.MCPLFile(path) as f:
        assert f.nparticles == expected_np
        assert f.stat_sum == expected_stats
        assert f.blobs == {'meta': b'\x01\x02\x03\x04'}
        non_ss = [c for c in f.comments if not c.startswith('stat:sum:')]
        assert non_ss == ['before comment', 'after comment']
        if expected_np:
            b = next(iter(f.particle_blocks))
            assert np.all(b.pdgcode == 2112)
            assert np.allclose(b.ekin, np.linspace(1.0, 3.0, expected_np))
            assert np.allclose(b.weight, 1.5)
            if userdata:
                assert np.array_equal(b.userdata['tag'], np.arange(expected_np, dtype=np.uint8))


def main():
    # 1. C and Python produce byte-for-byte identical updates (MCPL-3 and MCPL-4)
    for userdata in (False, True):
        suffix = 'v4' if userdata else 'v3'
        fc = f'upd_c_{suffix}.mcpl'
        fp = f'upd_py_{suffix}.mcpl'
        write_file(fc, nparticles=3, userdata=userdata)
        write_file(fp, nparticles=3, userdata=userdata)

        # dry_run must not touch the file
        before = pathlib.Path(fp).read_bytes()
        mcpl.update_stat_sum(fp, 'initial_ray_count', 12345.0, dry_run=True)
        assert pathlib.Path(fp).read_bytes() == before

        assert lib.mcpltest_updatestatsum_es(fc, 'initial_ray_count', 12345.0) == 0
        mcpl.update_stat_sum(fp, 'initial_ray_count', 12345.0)
        assert pathlib.Path(fc).read_bytes() == pathlib.Path(fp).read_bytes()
        check_file_contents(
            fp,
            {'initial_ray_count': 12345.0, 'other': 42.5},
            3,
            userdata=userdata,
        )

        # Update back to placeholder (-1 / None), zero, and max finite double
        for val, exp in [(-1.0, None), (0.0, 0.0), (1.7976931348623157e+308, 1.7976931348623157e+308)]:
            lib.mcpltest_updatestatsum(fc, 'other', val)
            mcpl.update_stat_sum(fp, 'other', val)
            assert pathlib.Path(fc).read_bytes() == pathlib.Path(fp).read_bytes()
            check_file_contents(
                fp,
                {'initial_ray_count': 12345.0, 'other': exp},
                3,
                userdata=userdata,
            )

        mcpl.update_stat_sum(fp, 'other', None)
        check_file_contents(
            fp,
            {'initial_ray_count': 12345.0, 'other': None},
            3,
            userdata=userdata,
        )

    # 2. Empty file (nparticles == 0)
    f0 = 'upd_empty.mcpl'
    write_file(f0, nparticles=0)
    assert lib.mcpltest_updatestatsum_es(f0, 'initial_ray_count', 99.0) == 0
    check_file_contents(f0, {'initial_ray_count': 99.0, 'other': 42.5}, 0)

    # 3. Error cases (C _es API and Python API)
    assert lib.mcpltest_updatestatsum_es_null(0) != 0
    assert lib.mcpltest_updatestatsum_es_null(1) != 0
    assert lib.mcpltest_updatestatsum_es(f0, 'missing_key', 1.0) != 0
    assert lib.mcpltest_updatestatsum_es('does_not_exist.mcpl', 'other', 1.0) != 0
    assert lib.mcpltest_updatestatsum_es(f0, 'other', -2.0) != 0
    assert lib.mcpltest_updatestatsum_es(f0, 'other', math.nan) != 0
    assert lib.mcpltest_updatestatsum_es(f0, 'other', math.inf) != 0
    assert lib.mcpltest_updatestatsum_es(f0, 'other', -math.inf) != 0

    expect_mcpl_error(lambda: mcpl.update_stat_sum(f0, 'missing_key', 1.0), 'missing key')
    expect_mcpl_error(lambda: mcpl.update_stat_sum('does_not_exist.mcpl', 'other', 1.0), 'missing file')
    for bad in (-2.0, math.nan, math.inf, -math.inf):
        expect_mcpl_error(lambda v=bad: mcpl.update_stat_sum(f0, 'other', v), f'bad value {bad}')

    # 4. Gzipped file must fail cleanly
    fgz = 'upd_gz.mcpl.gz'
    write_file(fgz, nparticles=2)
    assert lib.mcpltest_updatestatsum_es(fgz, 'other', 1.0) != 0
    expect_mcpl_error(lambda: mcpl.update_stat_sum(fgz, 'other', 1.0), 'gzipped file')

    # Verify f0 was untouched by failed updates
    check_file_contents(f0, {'initial_ray_count': 99.0, 'other': 42.5}, 0)


if __name__ == '__main__':
    main()
