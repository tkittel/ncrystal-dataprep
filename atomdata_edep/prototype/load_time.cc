////////////////////////////////////////////////////////////////////////////////
//                                                                            //
//  This file is part of NCrystal (see https://mctools.github.io/ncrystal/)   //
//                                                                            //
//  Copyright 2015-2026 NCrystal developers                                   //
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
// Loading time in ms of all materials of the standard library, for
// scripts/load_time.py. One line per material: name, Info object, absorption,
// scattering. Each is the shortest of five runs with empty caches.
//
// It only needs NCrystal itself, and also builds with NCrystal without
// resonances.

#include "NCrystal/NCrystal.hh"
#include <algorithm>
#include <chrono>
#include <cstdio>

namespace NC = NCrystal;

int main()
{
  auto now = []
  {
    using namespace std::chrono;
    return duration<double,std::milli>( steady_clock::now()
                                        .time_since_epoch() ).count();
  };
  std::vector<std::string> names;
  for ( auto& e : NC::DataSources::listAvailableFiles() )
    if ( e.factName == "stdlib" )
      names.push_back( e.name );
  std::sort( names.begin(), names.end() );
  for ( auto& name : names ) {
    const std::string cfg = "stdlib::" + name;
    double t_info = NC::kInfinity, t_abs = NC::kInfinity;
    double t_scat = NC::kInfinity;
    for ( int i = 0; i < 5; ++i ) {
      NC::clearCaches();
      const double t0 = now();
      auto info = NC::createInfo( cfg );
      const double t1 = now();
      auto absn = NC::createAbsorption( cfg );
      const double t2 = now();
      auto scat = NC::createScatter( cfg );
      const double t3 = now();
      t_info = std::min( t_info, t1 - t0 );
      t_abs = std::min( t_abs, t2 - t1 );
      t_scat = std::min( t_scat, t3 - t2 );
    }
    std::printf( "%s %.4f %.4f %.4f\n", name.c_str(), t_info, t_abs, t_scat );
  }
  return 0;
}
