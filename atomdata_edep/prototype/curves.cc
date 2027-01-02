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
#include "curves.hh"
#include <algorithm>
#include <cmath>
#include <map>
#include <stdexcept>
#include "NCrystal/ncapi.h"
#include "NCrystal/internal/atomdb/NCAtomDB.hh"
#include "NCAtomCurvesData.hh"

using namespace edep;
using cplx = std::complex<double>;

namespace {
  namespace data = NCrystal::AtomCurvesData;

  // Fractions of the isotopes of an element (mass number first)
  std::vector<std::pair<unsigned,double>> naturalIsotopes( unsigned Z )
  {
    std::vector<std::pair<unsigned,double>> res;
    double sum = 0.0;
    for ( auto& n : data::nuclides )
      if ( n.z == Z ) {
        res.emplace_back( n.a, NCrystal::AtomDB::getNaturalAbundance( Z, n.a ) );
        sum += res.back().second;
      }
    if ( res.empty() )
      throw std::runtime_error( "no natural isotopes for Z=" + std::to_string( Z ) );
    for ( auto& r : res )
      r.second /= sum;
    return res;
  }

  // P(E)=1/(p-E) with p=e0-i*hw, averaged over the thermal motion for absorption
  // and for scattering, with derivatives.
  struct Shape { cplx p, abs, dabs, sca, dsca; };

  // With E=v^2 and p=s^2, P is a sum of 1/(s-v) and 1/(s+v). With a=kT/A, the
  // average of 1/(s-v) over a Gaussian exp(-(v-v')^2/a) is given by w(z) with
  // z=(v-s)/sqrt(a). For absorption the average has another factor v'/v, and
  // for scattering v'^2/(v^2+a/2).
  Shape shape( const Nuclide::Pole& q, double a, double e, double wider = 0.0 )
  {
    static const Weideman<32> faddeeva;
    const double v = std::sqrt( e ), id = 1.0/std::sqrt( a ), k = 1.0/( e + 0.5*a );
    const cplx p( q.e0, -( q.hw + wider ) ), s = std::sqrt( p );
    struct Half { cplx v, d; };
    auto half = [&]( double x ) -> Half
    {
      const cplx z = ( x - s )*id;
      if ( std::norm( z ) > 900.0 ) {
        // First terms of the expansion in 1/z
        const cplx iz = 1.0/z, t = iz*iz;
        return { -id*iz*( 1.0 + t*( 0.5 + t*( 0.75 + 1.875*t ) ) ),
                 id*id*t*( 1.0 + t*( 1.5 + t*( 3.75 + 13.125*t ) ) ) };
      }
      const cplx g = cplx( 0.0, kSqrtPi*id )*faddeeva( z );
      return { g, -2.0*id*( id + z*g ) };
    };
    const Half h1 = half( v ), h2 = half( -v );
    Shape res;
    res.p = p;
    res.abs = ( 0.5/v )*( h1.v - h2.v );
    res.dabs = ( 0.5/e )*( 0.5*( h1.d + h2.d ) - res.abs );
    res.sca = k*( 0.5*s*( h1.v + h2.v ) - 1.0 );
    res.dsca = k*( ( 0.25/v )*s*( h1.d - h2.d ) - res.sca );
    return res;
  }
}

template<int N>
Weideman<N>::Weideman()
  : L( std::sqrt( N/std::sqrt( 2.0 ) ) )
{
  const int m = 2*N;
  for ( int n = 1; n <= N; ++n ) {
    double s = 0.0;
    for ( int k = 1 - m; k < m; ++k ) {
      const double th = k*kPi/m, t = L*std::tan( 0.5*th );
      s += std::exp( -t*t )*( L*L + t*t )*std::cos( n*th );
    }
    a[n-1] = s/( 2*m );
  }
}

template<int N>
cplx Weideman<N>::operator()( cplx z ) const
{
  const cplx iz( -z.imag(), z.real() );
  const cplx d = 1.0/( L - iz ), x = ( L + iz )*d;
  cplx p = a[N-1];
  for ( int n = N - 2; n >= 0; --n )
    p = p*x + a[n];
  return ( 2.0*p*d + 1.0/kSqrtPi )*d;
}

template struct edep::Weideman<24>;
template struct edep::Weideman<32>;

void edep::fadeRest( double e, VD& rest )
{
  const double w = kRestFade[1] - kRestFade[0], x = ( e - kRestFade[0] )/w;
  if ( x > 0.0 )
    rest = x < 1.0 ? VD{ 1.0 - x*x*( 3 - 2*x ), -6*x*( 1 - x )/w }*rest : VD{};
}

Spline::Spline( VectD x, VectD y, Ends ends )
  : m_x( std::move( x ) ), m_y( std::move( y ) ), m_d2( m_x.size() )
{
  const std::size_t n = m_x.size();
  if ( n < 3 )
    return;
  // Second derivatives
  auto rhs = [&]( std::size_t i ) { return ( m_y[i+1]-m_y[i] )/( m_x[i+1]-m_x[i] ) - ( m_y[i]-m_y[i-1] )/( m_x[i]-m_x[i-1] ); };
  std::size_t first = 0, last = n - 1; // where they are known
  if ( ends == Ends::Halfway ) {
    ++first;
    --last;
    for ( std::size_t i : { first, last } )
      m_d2[i] = 2*rhs( i )/( m_x[i+1]-m_x[i-1] );
  }
  // Tridiagonal equations for continuous slopes
  VectD c( n );
  for ( std::size_t i = first + 1; i < last; ++i ) {
    const double h0 = m_x[i]-m_x[i-1], h1 = m_x[i+1]-m_x[i];
    const double f = 1.0/( ( h0 + h1 )/3 - h0/6*c[i-1] );
    c[i] = h1/6*f;
    m_d2[i] = ( rhs( i ) - h0/6*m_d2[i-1] )*f;
  }
  for ( std::size_t i = last; i > first + 1; --i )
    m_d2[i-1] -= c[i-1]*m_d2[i];
  if ( ends == Ends::Halfway ) {
    m_d2[0] = n > 3 ? 2*m_d2[1] - m_d2[2] : m_d2[1];
    m_d2[n-1] = n > 3 ? 2*m_d2[n-2] - m_d2[n-3] : m_d2[1];
  }
}

VD Spline::operator()( double x ) const
{
  const std::size_t n = m_x.size();
  if ( n < 2 )
    return { n ? m_y[0] : 0.0, 0.0 };
  const std::size_t i = std::upper_bound( m_x.begin() + 1, m_x.end() - 1, x ) - m_x.begin() - 1, j = i + 1;
  const double h = m_x[j]-m_x[i], t = std::min( x, m_x.back() ), b = ( t-m_x[i] )/h, a = 1.0 - b, h2 = h*h/6;
  const double y = a*m_y[i] + b*m_y[j] + ( ( a*a - 1 )*a*m_d2[i] + ( b*b - 1 )*b*m_d2[j] )*h2;
  const double d = ( m_y[j]-m_y[i] )/h + ( ( 1 - 3*a*a )*m_d2[i] + ( 3*b*b - 1 )*m_d2[j] )*h2/h;
  return { y + ( x - t )*d, d };
}

std::shared_ptr<const Nuclide> Nuclide::load( unsigned Z, unsigned A )
{
  static std::map<std::pair<unsigned,unsigned>,std::shared_ptr<const Nuclide>> cache;
  auto& res = cache[{Z,A}];
  if ( res )
    return res;
  auto it = std::find_if( std::begin( data::nuclides ), std::end( data::nuclides ),
                          [&]( const data::Nuclide& x ) { return x.z == Z && x.a == A; } );
  if ( it == std::end( data::nuclides ) )
    throw std::runtime_error( "no curves for Z=" + std::to_string( Z ) + " A=" + std::to_string( A ) );
  // See the generated files for the format
  const float* p = it->data;
  auto n = std::make_shared<Nuclide>();
  n->awr = *p++;
  n->nstates = static_cast<unsigned>( *p++ );
  for ( unsigned j = 0; j < n->nstates; ++j )
    n->weights[j] = *p++;
  for ( unsigned j = 0; j <= n->nstates; ++j )
    for ( auto left = static_cast<unsigned>( *p++ ); left; --left ) {
      n->poles.push_back( { p[0], p[1], j < n->nstates ? int( j ) : -1, { p[2], p[3] }, { p[4], p[5] }, 0.0 } );
      p += 6;
    }
  auto points = [&]( double (*fx)( double ), double (*fy)( double ), Spline::Ends ends )
  {
    VectD x, y;
    for ( auto left = static_cast<unsigned>( *p++ ); left; --left ) {
      x.push_back( fx( *p++ ) );
      y.push_back( fy( *p++ ) );
    }
    return Spline( std::move( x ), std::move( y ), ends );
  };
  for ( unsigned k = 0; k < n->nBack(); ++k )
    n->back[k] = points( std::sqrt, []( double y ) { return y; }, Spline::Ends::Halfway );
  for ( auto& h : n->high )
    h = points( std::log, std::log, Spline::Ends::Natural );
  if ( p != it->data + it->n )
    throw std::runtime_error( "bad data" );
  // The product of two resonances is a sum of the same resonances:
  // sq = r*sum of conj(r_i)/(conj(p_i)-p), p=e0-i*hw
  for ( auto& a : n->poles ) {
    double re = 0.0, im = 0.0;
    for ( auto& q : n->poles )
      if ( a.state >= 0 && q.state == a.state ) {
        const double x = q.e0 - a.e0, y = q.hw + a.hw, d = 1.0/( x*x + y*y );
        re += d*( q.r.real()*x - q.r.imag()*y );
        im -= d*( q.r.imag()*x + q.r.real()*y );
      }
    a.sq = a.r*cplx( re, im );
  }
  std::sort( n->poles.begin(), n->poles.end(),
             []( const Pole& a, const Pole& b ) { return a.e0 < b.e0; } );
  return res = n;
}

VD Nuclide::background( unsigned k, double e ) const
{
  const double r = std::sqrt( std::max( e, 1e-5 ) );
  const VD v = back[k]( r );
  return { v.v, 0.5*v.d/r };
}

VD Nuclide::average( unsigned k, double e ) const
{
  const VectD& x = high[k].x();
  if ( x.empty() )
    return {};
  const double t = std::log( e );
  const VD v = high[k]( std::min( std::max( t, x.front() ), x.back() ) );
  const double y = std::exp( v.v );
  return { y, t > x.front() && t < x.back() ? y*v.d/e : 0.0 };
}

Element::Element( unsigned Z, unsigned A, const Reference& ref )
{
  if ( A )
    parts.push_back( { 1.0, Nuclide::load( Z, A ), { 0.0, 0.0 }, {} } );
  else
    for ( auto& i : naturalIsotopes( Z ) )
      parts.push_back( { i.second, Nuclide::load( Z, i.first ), { 0.0, 0.0 }, {} } );
  for ( auto& p : parts ) {
    const double f = p.nuc->awr/( p.nuc->awr + 1 );
    f2 += p.weight*f*f;
  }
  // The reference values are for room temperature. Values for each spin state,
  // from sums over all resonances with the shape far from them:
  struct State { double w, re; double* shift; };
  std::vector<State> states;
  double re = 0.0, var = 0.0;
  for ( auto& p : parts )
    for ( unsigned j = 0; j < p.nuc->nstates; ++j ) {
      const auto& n = *p.nuc;
      double x = n.background( 2+2*j, kThermal + 2*n.thermal( 293.15 ) ).v;
      for ( auto& q : n.poles )
        if ( q.state == (int)j )
          x += ( q.r*shape( q, n.thermal( 293.15 ), kThermal ).sca ).real();
      states.push_back( { p.weight*n.weights[j], x, &p.shift[j] } );
      re += states.back().w*x;
    }
  for ( auto& s : states )
    var += 4*kPi*s.w*( s.re - re )*( s.re - re );
  auto setShifts = [&]( double x )
  {
    for ( auto& s : states )
      *s.shift = ref.b - re + x*( s.re - re );
  };
  setShifts( 0.0 );
  adjustAbsorption( ref.abs*std::sqrt( kThermal ) );
  auto v = direct( 293.15, kThermal );
  // x changes the incoherent cross section by var*(2*x+x^2)
  if ( var > 1e-9 )
    setShifts( std::min( 3.0, std::sqrt( std::max( 0.0, 1.0 + ( ref.inc - v.inc.v - v.rest.v )/var ) ) - 1.0 ) );
  v = direct( 293.15, kThermal );
  const double left = ref.inc - v.inc.v - v.rest.v;
  if ( left > 0.0 )
    incadd = left;
  else if ( v.inc.v > 1e-9 )
    inc = { v.inc.v, std::max( left, -v.inc.v ) };
  // As long as scatref is 0, all scattering contributes to Im(b)
  v = direct( 293.15, kThermal );
  scatref = ( v.im.v/kOptical - v.abs.v )/( f2*std::sqrt( kThermal ) );
}

void Element::adjustAbsorption( double value )
{
  struct Share { double value; double* factor; };
  std::vector<Share> shares;
  double total = 0.0, levels = 0.0, other = 1.0;
  for ( auto& p : parts ) {
    const Nuclide& n = *p.nuc;
    p.level.assign( n.poles.size(), 1.0 );
    total += p.weight*n.background( 0, kThermal + n.thermal( 293.15 ) ).v;
    for ( std::size_t i = 0; i < n.poles.size(); ++i ) {
      auto& q = n.poles[i];
      const cplx P = shape( q, n.thermal( 293.15 ), kThermal ).abs;
      const double x = p.weight*q.a[1]*P.imag();
      total += p.weight*q.a[0]*P.real() + x;
      if ( x > 0.0 && q.e0 < 1000.0 ) {
        levels += x;
        shares.push_back( { x, &p.level[i] } );
      }
    }
  }
  if ( total > levels )
    shares.push_back( { total - levels, &other } );
  double missing = value - total;
  while ( !shares.empty() ) {
    double sum = 0.0;
    for ( auto& s : shares )
      sum += s.value*s.value;
    const double f = missing/sum;
    for ( auto& s : shares )
      *s.factor = std::max( 0.0, 1.0 + f*s.value );
    // Without those which are zero, less is missing for the others
    auto it = std::remove_if( shares.begin(), shares.end(), []( const Share& s ) { return *s.factor == 0.0; } );
    if ( it == shares.end() )
      break;
    for ( auto i = it; i != shares.end(); ++i )
      missing += i->value;
    shares.erase( it, shares.end() );
  }
  absadd = ( other - 1.0 )*std::max( 0.0, total - levels );
}

std::size_t Element::nPoles() const
{
  std::size_t n = 0;
  for ( auto& p : parts )
    n += p.nuc->poles.size();
  return n;
}

VD Element::change( VD x, const Change& c )
{
  // x+diff*h(x/value) with h(u)=u for u<1 and 2-1/u above
  if ( !( x.v > c.value ) )
    return ( 1.0 + c.diff/c.value )*x;
  return { x.v + c.diff*( 2.0 - c.value/x.v ), x.d*( 1.0 + c.diff*c.value/( x.v*x.v ) ) };
}

Values Element::adjusted( VD a, VD re, VD im, VD sca, VD rest, double e ) const
{
  Values v;
  const double r = std::sqrt( e );
  v.abs = a.v > 0.0 ? a : VD{};
  v.re = re;
  v.rest = rest.v > 0.0 ? rest : VD{};
  fadeRest( e, v.rest );
  VD inc = sca - 4*kPi*( re*re + im*im );
  if ( inc.v < 0.0 )
    inc = VD{};
  if ( v.rest.v > inc.v )
    v.rest = inc; // is less precise
  inc = inc - v.rest;
  v.inc = change( inc, this->inc ) + VD{ incadd, 0.0 };
  // What is missing in the imaginary part is added to all scattering lengths, which
  // does not change the incoherent part
  const VD more = sca + v.inc - inc - VD{ scatref, 0.0 };
  v.im = kOptical*( v.abs + ( more.v > 0.0 ? f2*( more*VD{ r, 0.5/r } ) : VD{} ) );
  v.coh = 4*kPi*( v.re*v.re + v.im*v.im );
  v.tot = v.coh + v.inc + v.rest;
  return v;
}

Values Element::direct( double temperature, double e, double wider ) const
{
  VD a{ absadd, 0.0 }, re, im, sca, rest;
  for ( auto& p : parts ) {
    const Nuclide& n = *p.nuc;
    const double th = n.thermal( temperature ), es = e + 2*th;
    a += p.weight*n.background( 0, e + th );
    sca += p.weight*n.background( 1, es );
    VD sre[2], sim[2], ssq[2]; // sums over resonances
    VD lre[2], lim[2]; // times the change of the energy
    for ( auto& q : n.poles ) {
      const auto s = shape( q, th, e, wider );
      const VD R{ s.sca.real(), s.dsca.real() }, I{ s.sca.imag(), s.dsca.imag() };
      const double a0 = p.weight*q.a[0], a1 = p.weight*p.level[&q - n.poles.data()]*q.a[1];
      a += a0*VD{ s.abs.real(), s.dabs.real() } + a1*VD{ s.abs.imag(), s.dabs.imag() };
      if ( q.state < 0 ) {
        sca += p.weight*( q.r.real()*R + q.r.imag()*I );
        continue;
      }
      const cplx b = q.r*s.sca, db = q.r*s.dsca;
      sre[q.state] += VD{ b.real(), db.real() };
      sim[q.state] += VD{ b.imag(), db.imag() };
      const cplx l = ( s.p - es )*b - q.r, dl = ( s.p - es )*db - b;
      lre[q.state] += VD{ l.real(), dl.real() };
      lim[q.state] += VD{ l.imag(), dl.imag() };
      ssq[q.state] += 2.0*( q.sq.real()*R - q.sq.imag()*I );
    }
    for ( unsigned j = 0; j < n.nstates; ++j ) {
      const double w = p.weight*n.weights[j];
      const VD Br = n.background( 2+2*j, es ) + VD{ p.shift[j], 0.0 }, Bi = n.background( 3+2*j, es );
      re += w*( Br + sre[j] );
      im += w*( Bi + sim[j] );
      // The background changes within the Doppler width. As if it was linear:
      const double x = 2*th*( Br.d*Br.d + Bi.d*Bi.d );
      const VD linear = VD{ x*e, x } + 2.0*( Br.d*lre[j] + Bi.d*lim[j] );
      sca += ( 4*kPi*w )*( Br*Br + 2.0*( Br*sre[j] ) + Bi*Bi + 2.0*( Bi*sim[j] ) + ssq[j] + linear );
      rest += ( 4*kPi*w )*( ssq[j] - sre[j]*sre[j] - sim[j]*sim[j] + linear );
    }
  }
  return adjusted( a, re, im, sca, rest, e );
}
