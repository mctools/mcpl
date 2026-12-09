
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

# Check that the public names of the Python API in released versions of MCPL
# are still available in the mcpl package, and that the mcpl.mcpl module (which
# was a single-file module containing everything until MCPL 2.2.8) gives errors
# which tell what to use instead.

#__all__ of mcpl and mcpl.mcpl in MCPL 2.2.8:
released_names = [ 'MCPLError', 'MCPLFile', 'MCPLParticle', 'MCPLParticleBlock',
                   'app_pymcpltool', 'collect_stats', 'convert2ascii', 'dump_file',
                   'dump_stats', 'encode_stat_sum', 'is_valid_stat_sum_key',
                   'plot_stats' ]

def main():
    import mcpldev
    for n in released_names:
        assert hasattr(mcpldev, n), f'mcpl.{n} missing'
        assert n in mcpldev.__all__, f'{n} missing in mcpl.__all__'
    for n in mcpldev.__all__:
        assert hasattr(mcpldev, n), f'mcpl.{n} in __all__ but missing'
    print(f'All {len(released_names)} released names are available in mcpl')

    assert not hasattr(mcpldev, 'mcpl')
    try:
        mcpldev.mcpl  # noqa: B018
    except AttributeError as e:
        print(f'mcpl.mcpl gives AttributeError: {e}')
    for stmt in ( 'import mcpldev.mcpl',
                  'from mcpldev.mcpl import MCPLFile',
                  'from mcpldev import mcpl' ):
        try:
            exec(stmt, {})  # noqa: S102
        except ImportError as e:
            print(f'"{stmt}" gives ImportError: {e}')
        else:
            raise AssertionError(f'no error from "{stmt}"')

if __name__ == '__main__':
    main()
