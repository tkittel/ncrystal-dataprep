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
#include "cubics.hh"

using namespace edep;

namespace {
  double cubic( const double* c, double u )
  {
    return c[0] + u*( c[1] + u*( c[2] + u*c[3] ) );
  }
  // Coefficients in v of a cubic in u=a+b*v:
  void shift( const double* c, double a, double b, double* r )
  {
    const double x = c[2] + 3.0*c[3]*a;
    r[0] = cubic( c, a );
    r[1] = b*( c[1] + a*( 2.0*c[2] + 3.0*c[3]*a ) );
    r[2] = b*b*x;
    r[3] = b*b*b*c[3];
  }

  // The two polynomials of e*xs = P + sqrt(e)*Q in [lo,lo+w], which must be
  // within one interval i of the table (or -1 below it, or the last energy).
  // Terms r/e are described by a cubic: err is increased by the largest possible
  // error of e*xs. Returns which polynomials are used: 1 for P, 2 for Q
  int polynomials( const IsoXSTable& t, std::ptrdiff_t i, double lo, double w, double* p, double* q, double& err )
  {
    int used = 0;
    double r = 0.0;
    if ( i < 0 ) {
      q[0] = t.tail[0];
      p[0] = t.tail[1]*lo;
      p[1] = t.tail[1]*w;
      p[2] = p[3] = q[1] = q[2] = q[3] = 0.0;
      return 3;
    }
    if ( i + 1 >= (std::ptrdiff_t)t.E.size() ) {
      p[0] = t.tail[3]*lo + t.tail[2];
      p[1] = t.tail[3]*w;
      p[2] = p[3] = 0.0;
      r = t.tail[4];
      used = 1;
    } else {
      const double iw = 1.0/( t.E[i+1] - t.E[i] ), a = ( lo - t.E[i] )*iw, b = w*iw;
      if ( !t.p.empty() ) {
        shift( &t.p[4*i], a, b, p );
        used |= 1;
      }
      if ( !t.q.empty() ) {
        shift( &t.q[4*i], a, b, q );
        used |= 2;
      }
      if ( !t.r.empty() )
        r = t.r[i];
    }
    if ( r ) {
      double c[4];
      const double hi = lo + w, x = w/lo;
      hermite( w, { r/lo, -r/( lo*lo ) }, { r/hi, -r/( hi*hi ) }, c );
      for ( int k = 0; k < 4; ++k )
        p[k] = c[k] + ( used & 1 ? p[k] : 0.0 );
      used |= 1;
      err += std::fabs( r/lo )*x*x*x*x/16;
    }
    return used;
  }

  // Add the product of two cubics, as a cubic, and return the largest error.
  double product( const double* a, const double* g, double* res )
  {
    double s[7];
    s[0] = a[0]*g[0];
    s[1] = a[0]*g[1] + a[1]*g[0];
    s[2] = a[0]*g[2] + a[1]*g[1] + a[2]*g[0];
    s[3] = a[0]*g[3] + a[1]*g[2] + a[2]*g[1] + a[3]*g[0];
    s[4] = a[1]*g[3] + a[2]*g[2] + a[3]*g[1];
    s[5] = a[2]*g[3] + a[3]*g[2];
    s[6] = a[3]*g[3];
    const double q2 = s[6], q1 = s[5] + 2.0*q2, q0 = s[4] + 2.0*q1 - q2;
    res[0] += s[0];
    res[1] += s[1];
    res[2] += s[2] - q0;
    res[3] += s[3] - q1 + 2.0*q0;
    // q is within the range of its Bernstein coefficients
    return std::max( { std::fabs( q0 ), std::fabs( q0 + 0.5*q1 ), std::fabs( q0 + q1 + q2 ) } )/16;
  }
}

double Cubics::operator()( double e ) const
{
  if ( E.empty() || !( e >= E.front() ) )
    return below;
  if ( !( e < E.back() ) )
    return above;
  const std::size_t i = NCrystal::fastUpperBoundIdx( E.data(), E.size(), e ) - 1;
  return cubic( &c[4*i], ( e - E[i] )/( E[i+1] - E[i] ) );
}

IsoXSTable edep::sumOfProducts( const std::vector<std::pair<const IsoXSTable*,const Cubics*>>& in,
                                double reltol, double elow )
{
  // All energies, by merging sorted lists
  VectD E, tmp;
  auto include = [&]( const VectD& x )
  {
    const auto it = std::lower_bound( x.begin(), x.end(), elow );
    if ( E.empty() ) {
      E.assign( it, x.end() );
    } else {
      tmp.clear();
      tmp.reserve( E.size() + ( x.end()-it ) );
      std::set_union( E.begin(), E.end(), it, x.end(), std::back_inserter( tmp ) );
      E.swap( tmp );
    }
  };
  IsoXSTable res;
  struct Input { const IsoXSTable* t; const Cubics* g; std::ptrdiff_t i, j; };
  std::vector<Input> inp;
  for ( auto& x : in ) {
    include( x.first->E );
    include( x.second->E );
    const double g0 = x.second->below, g1 = x.second->above;
    for ( int k = 0; k < 5; ++k )
      res.tail[k] += ( k < 2 ? g0 : g1 )*x.first->tail[k];
    inp.push_back( { x.first, x.second, -1, -1 } );
  }
  if ( elow > 0.0 && ( E.empty() || E.front() > elow ) )
    E.insert( E.begin(), elow );
  if ( E.size() == 1 )
    E.push_back( 2.0*E.back() );
  res.E.reserve( E.size()*5/4 );
  res.p.reserve( 5*E.size() );
  res.q.reserve( 5*E.size() );
  // Start in the right intervals
  for ( auto& x : inp ) {
    auto before = [&]( const VectD& v ) { return std::upper_bound( v.begin(), v.end(), E.front() ) - v.begin() - 1; };
    x.i = before( x.t->E );
    x.j = before( x.g->E );
  }
  int usedall = 0;
  double stack[64];
  for ( std::size_t m = 0; m + 1 < E.size(); ++m ) {
    for ( auto& x : inp ) {
      while ( x.i + 1 < (std::ptrdiff_t)x.t->E.size() && x.t->E[x.i+1] <= E[m] )
        ++x.i;
      while ( x.j + 1 < (std::ptrdiff_t)x.g->E.size() && x.g->E[x.j+1] <= E[m] )
        ++x.j;
    }
    double lo = E[m];
    int ns = 0;
    stack[ns++] = E[m+1];
    while ( ns ) {
      const double hi = stack[ns-1], w = hi - lo;
      double P[4] = { 0 }, Q[4] = { 0 }, errp = 0.0, errq = 0.0;
      for ( auto& x : inp ) {
        double p[4], q[4], err = 0.0;
        const int used = polynomials( *x.t, x.i, lo, w, p, q, err );
        const Cubics& c = *x.g;
        usedall |= used;
        if ( x.j < 0 || x.j + 1 >= (std::ptrdiff_t)c.E.size() ) {
          const double g = x.j < 0 ? c.below : c.above;
          for ( int k = 0; k < 4 && ( used & 1 ); ++k )
            P[k] += g*p[k];
          for ( int k = 0; k < 4 && ( used & 2 ); ++k )
            Q[k] += g*q[k];
          errp += err*std::fabs( g );
          continue;
        }
        double g[4];
        const double iw = 1.0/( c.E[x.j+1] - c.E[x.j] );
        shift( &c.c[4*x.j], ( lo - c.E[x.j] )*iw, w*iw, g );
        if ( used & 1 )
          errp += product( p, g, P );
        if ( used & 2 )
          errq += product( q, g, Q );
        errp += err*std::max( std::fabs( g[0] ), std::fabs( g[0]+g[1]+g[2]+g[3] ) );
      }
      if ( ( errp > 0.0 || errq > 0.0 ) && ns < 60 ) {
        auto value = [&]( double u ) { return std::fabs( cubic( P, u ) + ( usedall & 2 ? std::sqrt( lo + w*u )*cubic( Q, u ) : 0.0 ) ); };
        const double v0 = value( 0.0 ), v1 = value( 0.5 ), v2 = value( 1.0 );
        const double v = std::max( std::min( { v0, v1, v2 } ), 0.01*std::max( { v0, v1, v2 } ) );
        if ( errp + std::sqrt( hi )*errq > reltol*v ) {
          stack[ns++] = 0.5*( lo + hi );
          continue;
        }
      }
      res.E.push_back( lo );
      res.p.insert( res.p.end(), P, P+4 );
      res.q.insert( res.q.end(), Q, Q+4 );
      lo = hi;
      --ns;
    }
  }
  res.E.push_back( E.back() );
  auto zero = []( const VectD& v ) { return std::all_of( v.begin(), v.end(), []( double x ) { return x == 0.0; } ); };
  if ( zero( res.p ) )
    res.p.clear();
  if ( zero( res.q ) )
    res.q.clear();
  return res;
}

IsoXSTable edep::joined( IsoXSTable res, const IsoXSTable& upper )
{
  VectD& E = res.E;
  const double e = upper.E.front();
  // Whole intervals of the first table below e, and what remains up to e, which
  // is part of an interval or of the formula above the last energy
  const std::size_t n = std::upper_bound( E.begin(), E.end(), e ) - E.begin(), m = n ? n - 1 : 0;
  const bool gap = n && E[m] < e;
  double p[4] = { 0 }, q[4] = { 0 }, r = 0.0;
  if ( gap && n == E.size() ) {
    p[0] = res.tail[3]*E[m] + res.tail[2];
    p[1] = res.tail[3]*( e - E[m] );
    r = res.tail[4];
  } else if ( gap ) {
    const double b = ( e - E[m] )/( E[n] - E[m] );
    if ( !res.p.empty() )
      shift( &res.p[4*m], 0.0, b, p );
    if ( !res.q.empty() )
      shift( &res.q[4*m], 0.0, b, q );
    if ( !res.r.empty() )
      r = res.r[m];
  }
  // Large tables are changed in place
  for ( int k = 2; k < 5; ++k )
    res.tail[k] = upper.tail[k];
  E.resize( gap ? n : m );
  E.insert( E.end(), upper.E.begin(), upper.E.end() );
  const std::size_t ntot = E.size() - 1;
  auto join = [&]( VectD& v, const double* middle, const VectD& b, std::size_t size )
  {
    if ( v.empty() && b.empty() && std::all_of( middle, middle + size, []( double x ) { return x == 0.0; } ) )
      return;
    v.resize( size*m, 0.0 );
    if ( gap )
      v.insert( v.end(), middle, middle + size );
    v.insert( v.end(), b.begin(), b.end() );
    v.resize( size*ntot, 0.0 );
  };
  join( res.p, p, upper.p, 4 );
  join( res.q, q, upper.q, 4 );
  join( res.r, &r, upper.r, 1 );
  return res;
}
