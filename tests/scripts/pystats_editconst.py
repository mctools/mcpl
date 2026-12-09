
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


# Statistics of fields which the header fixes for all particles (universal
# weight and PDG code, no polarisation, no userflags), with edits changing them:
# the edited values must be used, not the ones from the header.

import mcpldev as mcpl
from MCPLTestUtils.dirs import test_data_dir


def show( subdir, fn, edit ):
    f = mcpl.MCPLFile( test_data_dir.joinpath(subdir,fn), edit = edit )
    s = mcpl.collect_stats( f )
    print(f'---- {fn} with edit {edit!r}:')
    for k in ('weight','polx'):
        print(f'  {k}: mean {float(s[k]["mean"]):g}, min {float(s[k]["min"]):g},'
              f' max {float(s[k]["max"]):g}')
    for k in ('pdgcode','userflags'):
        print(f'  {k}: values {[int(v) for v in s[k]["unique_values"]]}')
    print(f'  sum(weights): {float(s["file"]["integral"]):g}')

for edit in (None, 'weight *= 2', 'polx = 0.5', 'pdgcode = 22', 'userflags = 7'):
    show('ref','reffile_uw.mcpl.gz',edit)
show('reffmt2','reffile_2.mcpl','pdgcode = 22')
