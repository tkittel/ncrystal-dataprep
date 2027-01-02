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
// Curves of NCrystal for isotopes, for scripts/check_ncrystal.py. Needs NCrystal
// with the curves in it, but no other files of this folder.
//
// Input is binary doubles: Z, A, b (sqrt(barn)), incoherent and absorption cross
// sections (barn) at 2200 m/s, temperature (K), number of energies, and the
// energies (eV), and so on for the next curves. Output has for each energy:
// absorption times sqrt(E), real and imaginary part of b, and the incoherent cross
// section. The number of points of all curves is written to stderr.

#include "NCrystal/internal/atomdb/NCAtomCurves.hh"
#include "NCrystal/internal/atomdb/NCAtomDBExtender.hh"
#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

namespace NC = NCrystal;

namespace {
  double evaluate( const NC::CubicCurve& f, double e )
  {
    const double x = std::min( std::max( e, f.x.front() ), f.x.back() );
    const auto it = std::upper_bound( f.x.begin() + 1, f.x.end() - 1, x );
    const std::size_t i = it - f.x.begin() - 1;
    const double u = ( x - f.x[i] )/( f.x[i+1] - f.x[i] ), *c = &f.c[4*i];
    return c[0] + u*( c[1] + u*( c[2] + u*c[3] ) );
  }

  std::string text( double x )
  {
    char buf[40];
    std::snprintf( buf, sizeof(buf), "%.17g", x );
    return buf;
  }
}

int main()
{
  std::size_t npoints = 0;
  double h[7];
  std::vector<double> energies;
  while ( std::fread( h, sizeof(double), 7, stdin ) == 7 ) {
    energies.resize( std::size_t( h[6] ) );
    if ( std::fread( energies.data(), sizeof(double), energies.size(), stdin ) != energies.size() )
      return 1;
    const auto element = NC::AtomUtils::elementZToName( unsigned( h[0] ) );
    const std::string A = std::to_string( unsigned( h[1] ) ), name = element + A;
    NC::AtomDBExtender db;
    db.addData( name + " " + A + "u " + text( 10*h[2] ) + "fm " + text( h[3] ) + "b " + text( h[4] ) + "b" );
    const auto data = db.lookupAtomData( name )->createEnergyDependencyData( NC::Temperature{ h[5] } );
    const NC::AtomCurves::CurvePtr curves[] = { NC::AtomCurves::captureXSTimesSqrtE( data ), NC::AtomCurves::cohScatLenReal( data ),
                                                NC::AtomCurves::cohScatLenImag( data ), NC::AtomCurves::incohXS( data ) };
    for ( auto& c : curves )
      npoints += c->x.size();
    for ( double e : energies )
      for ( auto& c : curves ) {
        const double y = evaluate( *c, e );
        std::fwrite( &y, sizeof(double), 1, stdout );
      }
  }
  std::fprintf( stderr, "%zu\n", npoints );
}
