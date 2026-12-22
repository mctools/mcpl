////////////////////////////////////////////////////////////////////////////////
//                                                                            //
//  This file is part of MCPL (see https://mctools.github.io/mcpl/)           //
//                                                                            //
//  Copyright 2015-2026 MCPL developers.                                      //
//                                                                            //
//  Licensed under the Apache License, Version 2.0 (the "License");           //
//  you may not use this file except in compliance with the License.          //
//  You may obtain a copy of the License at                                   //
//                                                                            //
//      http://www.apache.org/licenses/LICENSE-2.0                            //
//                                                                            //
//  Unless required by applicable law or agreed to in writing, software       //
//  distributed under the License is distributed on an "AS IS" BASIS,         //
//  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  //
//  See the License for the specific language governing permissions and       //
//  limitations under the License.                                            //
//                                                                            //
////////////////////////////////////////////////////////////////////////////////

#include "mcpltestmodutils.h"

MCPLTEST_CTYPE_DICTIONARY
{
  return
    "void mcpltest_updatestatsum( const char *, const char *, double );"
    "int mcpltest_updatestatsum_es( const char *, const char *, double );"
    "int mcpltest_updatestatsum_es_null( int );"
    ;
}

MCPLTEST_CTYPES void mcpltest_updatestatsum( const char * filename,
                                             const char * key, double value )
{
  mcpl_hdr_update_stat_sum( filename, key, value );
}

MCPLTEST_CTYPES int mcpltest_updatestatsum_es( const char * filename,
                                               const char * key, double value )
{
  mcpl_errstate_t es = {0};
  mcpl_hdr_update_stat_sum_es( filename, key, value, &es );
  return es.code;
}

MCPLTEST_CTYPES int mcpltest_updatestatsum_es_null( int which )
{
  mcpl_errstate_t es = {0};
  if ( which == 0 )
    mcpl_hdr_update_stat_sum_es( NULL, "foo", 1.0, &es );
  else
    mcpl_hdr_update_stat_sum_es( "foo.mcpl", NULL, 1.0, &es );
  return es.code;
}
