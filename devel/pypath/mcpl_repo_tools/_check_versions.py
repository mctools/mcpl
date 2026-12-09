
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

def get_versionfile_version( path ):
    assert path.name=='VERSION'
    return path.read_text().strip()

def get_py_version( path ):
    import ast
    t = ( path ).read_text()
    for line in t.splitlines():
        if line.startswith('__version__'):
            var,val = line.split('=')
            assert var.rstrip()=='__version__'
            return ast.literal_eval(val.strip())

def get_toml_version( path ):
    from .toml import parse_toml
    assert path.name == 'pyproject.toml'
    return parse_toml( path )['project']['version']

def check_mcpl_metapkg_version( path ):
    from .toml import parse_toml
    assert path.name == 'pyproject.toml'
    t = parse_toml( path )
    d = t['project']['dependencies']
    v = t['project']['version']
    for pn in 'mcpl-core','mcpl-python':
        e = f'{pn}=={v}'
        if e not in d:
            raise SystemExit(f'Missing pinned dependency on {e} in {path}')
    return v

def get_cmake_version_impl( path, projname ):
    assert path.name == 'CMakeLists.txt'
    lv = [ line for line in path.read_text().splitlines()
           if line.startswith('project(' ) ]
    assert len(lv)==1
    assert lv[0].startswith(f'project( {projname} VERSION ')
    return lv[0][len(f'project( {projname} VERSION '):].split()[0]

def get_cmake_version_MCPL( path ):
    return get_cmake_version_impl( path, 'MCPL' )

def get_cmake_version_MCPLExtra( path ):
    return get_cmake_version_impl( path, 'MCPLExtra' )

def get_cmake_findmcpl_version( path ):
    #The version in the find_package( MCPL <version> ...) calls:
    prefix = 'find_package( MCPL '
    vs = { line.strip()[len(prefix):].split()[0]
           for line in path.read_text().splitlines()
           if line.strip().startswith(prefix) }
    if len(vs) != 1:
        raise SystemExit(f'Expected find_package( MCPL <version> ...) calls'
                         f' with the same version in {path}')
    return vs.pop()

def check_versions():
    from .dirs import reporoot

    versions = [
        ( get_versionfile_version, 'VERSION' ),
        ( get_py_version, 'mcpl_python/src/mcpl/__init__.py' ),
        ( get_py_version, 'mcpl_python/src/mcpl/_common.py' ),
        ( get_toml_version, 'mcpl_core/pyproject.toml' ),
        ( get_toml_version, 'mcpl_core/empty_pypkg/pyproject.toml' ),
        ( check_mcpl_metapkg_version, 'mcpl_metapkg/pyproject.toml' ),
        ( get_cmake_version_MCPL, 'mcpl_core/CMakeLists.txt' ),
        ( get_cmake_version_MCPLExtra, 'mcpl_extra/CMakeLists.txt' ),
        ( get_toml_version, 'mcpl_extra/pyproject.toml' ),
        ( get_cmake_findmcpl_version, 'mcpl_extra/CMakeLists.txt',
          ' (find_package)' ),
    ]

    versions_found = []
    labelmaxlen = max(len(subpath+''.join(note)) for fct, subpath, *note in versions)

    print("Extracted versions:")
    for fct, subpath, *note in versions:
        v = fct( reporoot / subpath )
        print(f"   {(subpath+''.join(note)).ljust(labelmaxlen)} : {v}")
        versions_found.append(v)

    if len(set(versions_found)) == 1:
        print("All OK!")
    else:
        raise SystemExit('ERROR: Inconsistencies detected')

def main():
    check_versions()

if __name__=='__main__':
    main()
