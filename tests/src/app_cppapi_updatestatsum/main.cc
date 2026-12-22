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

// NEEDS: C++17

#include "mcpltest_cpputils.hh"

using mcpltest::require;
using mcpltest::expect_throw;

int main()
{
  const char * fn = "cpp_updatestatsum.mcpl";
  {
    mcpl::MCPLOutFile out( fn, mcpl::AllowOverwrite::Yes );
    out.reserve_stat_sum( "initial_ray_count" );
    out.add_stat_sum( "other", 7.5 );
    auto p = out.new_particle();
    p.set_pdgcode( 2112 );
    p.set_ekin( 1.0 );
    p.set_direction( 0.0, 0.0, 1.0 );
    p.set_weight( 1.0 );
    out.add( p );
    out.close();
  }

  mcpl::update_stat_sum( fn, "initial_ray_count", 1000.0 );
  {
    mcpl::MCPLFile f( fn );
    require( f.nparticles() == 1, "nparticles preserved" );
    require( f.stat_sum( "initial_ray_count" ) == 1000.0, "updated value" );
    require( f.stat_sum( "other" ) == 7.5, "other stat_sum preserved" );
  }

  mcpl::update_stat_sum( fn, "other", -1.0 );
  {
    mcpl::MCPLFile f( fn );
    require( !f.stat_sum( "other" ).has_value(), "reset to unavailable" );
  }

  expect_throw( "missing key",
                [&]{ mcpl::update_stat_sum( fn, "nope", 1.0 ); } );
  expect_throw( "invalid value",
                [&]{ mcpl::update_stat_sum( fn, "other", -2.0 ); } );
  expect_throw( "missing file",
                []{ mcpl::update_stat_sum( "nosuch_file.mcpl", "other", 1.0 ); } );

  return 0;
}
