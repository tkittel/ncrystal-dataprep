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
// Materials with energy dependent scattering lengths and absorption, compared
// with NCrystal's own processes: size of the tables, loading time, time for
// cross sections and for scatterings, and precision.
//
// Usage: materials <emax> <ebragg> <reltol> <cfg-string> [<cfg-string>...]
//
// emax: upper end of the resonances (eV). They fade out from emax/sqrt(2) on, see
//   UpperEnd in tables.hh. Curves go on to 16 MeV if emax is 1000.
// ebragg: the same for exact Bragg diffraction in compounds. Above it, NCrystal's
//   own diffraction is multiplied by a common factor for all planes, which gives
//   the right cross section when there are many planes. Not used for materials
//   with one kind of atom, where |b|^2 is always a common factor.
// reltol: tolerance of products of tables and factors.
//
// Curves which change by less than half of errorLimit() in tables.hh (0.01% below
// 5 eV, 0.1% below 20 eV and 1% above) are replaced by the constant values of
// NCrystal, also in part of the range, from the lowest energy to where they start
// to change by more than half of that.
//
// The extra loading time printed is what resonances add to the time NCrystal needs
// without them: the curves of all atoms, the factors and tables of Bragg
// diffraction, and the tables of all scattering and of absorption. The time for
// the table of all scattering without resonances is subtracted. Not included:
// reading the files, preparing products of resonances (once per isotope and
// program, 3 ms for U235 and much less for others), and calculating several
// structure factors per plane in compounds (see plane_sums.cc).
//
// Environment: DUMP=<file> to write curves from 0.1 meV on: energy (eV), total
// scattering per atom (barn) without and with resonances, and the same for
// absorption. VERBOSE=1 for details, NOTIMING=1 to skip the time per cross section
// and scattering, NCHECK=n to check the cross section at n random energies below
// emax, n above, and n peaks and minima, against NCrystal with constant values,
// set to those at that energy. Errors are relative to the cross section, or to a
// tenth of that of bound atoms if larger. Those of absorption are relative to
// itself plus 1% of the scattering of bound atoms.
//
// In compounds, elements get own terms in Bragg diffraction only if the change of
// their coherent elastic scattering is above 0.1% of all of their scattering.

#include "NCrystal/NCrystal.hh"
#include "NCrystal/factories/NCFactImpl.hh"
#include "NCrystal/internal/dyninfoutils/NCDynInfoUtils.hh"
#include "NCrystal/internal/vdos/NCVDOSLux.hh"
#include "tables.hh"
#include "processes.hh"
#include <algorithm>
#include <cstring>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>

namespace NC = NCrystal;
using namespace edep;

namespace {
  constexpr double k4Pi = 12.566370614359172;

  double now()
  {
    return std::chrono::duration<double,std::milli>( std::chrono::steady_clock::now().time_since_epoch() ).count();
  }

  // For what is made from the curves. With their own errors, this should stay
  // within half of the limits, as the other half is for the data.
  double tolerance( double e ) { return 0.5*errorLimit( e ); }

  // Elements get their own sums in Bragg diffraction if the change of their
  // coherent elastic scattering is above this, relative to all scattering. Smaller
  // changes are part of incoherent elastic scattering, so they are only right on
  // average over many planes.
  constexpr double kOwnSums = 1e-3;

  struct Atom {
    std::string name;
    unsigned Z, A;                            // A=0 for elements
    double fraction, teff, mass, b, inc, abs; // b in sqrt(barn)
    double msd = 1.0;                         // Aa^2, all 1 if not available
    // Share of elastic scattering: average of exp(-q^2*msd)
    double elasticShare( double e ) const
    {
      const double x = 4*e/2.0721e-3*msd;
      return -std::expm1( -x )/x;
    }
    VectD E;
    std::vector<Values> v;
    UpperEnd end;
    Cubics fabs, felas, ftot, frest;
    std::size_t npoles = 0;
    bool varies = false, absvaries = false; // scattering, absorption
    bool bvaries = false;                   // b in Bragg diffraction

    Values constants() const
    {
      Values v;
      v.abs.v = abs*std::sqrt( kThermal );
      v.re.v = b;
      v.coh.v = k4Pi*b*b;
      v.inc.v = inc;
      v.tot.v = v.coh.v + inc;
      return v;
    }
    // Cubics between the energies. The index i is updated.
    Values at( double e, std::size_t& i ) const
    {
      while ( i + 2 < E.size() && E[i+1] <= e )
        ++i;
      if ( E[i] == e )
        return v[i];
      const double w = E[i+1]-E[i], iw = 1.0/w, u = ( e-E[i] )*iw;
      auto f = [&]( const VD& a, const VD& b ) -> VD
      {
        const double dv = b.v-a.v, d0 = w*a.d, d1 = w*b.d, c2 = 3*dv-2*d0-d1, c3 = d0+d1-2*dv;
        return { a.v+u*( d0+u*( c2+u*c3 ) ), ( d0+u*( 2*c2+3*u*c3 ) )*iw };
      };
      const Values &a = v[i], &b = v[i+1];
      return { f( a.abs, b.abs ), f( a.re, b.re ), f( a.im, b.im ), f( a.coh, b.coh ),
               f( a.inc, b.inc ), f( a.rest, b.rest ), f( a.tot, b.tot ) };
    }
    void calculate( double emax )
    {
      const Element el( Z, A, Reference{ b, inc, abs } );
      npoles = el.nPoles();
      AtomTables t( el, teff, emax, UpperEnd::start( emax ) );
      end = UpperEnd( el, teff, emax );
      end.apply( t );
      E = std::move( t.E );
      v = std::move( t.v );
    }
  };

  // cfg-string parameters replacing b (sqrt(barn)) and incoherent cross section
  std::string atomdb( const std::vector<Atom>& atoms, const std::vector<std::pair<double,double>>& vals )
  {
    std::string s = ";atomdb=";
    for ( std::size_t i = 0; i < atoms.size(); ++i ) {
      char buf[256];
      std::snprintf( buf, sizeof(buf), "%s%s:%.15gu:%.15gfm:%.15gb:0.0b", i ? "@" : "", atoms[i].name.c_str(),
                     atoms[i].mass, 10*vals[i].first, vals[i].second );
      s += buf;
    }
    return s;
  }

  // All energies of several elements, and some around ebragg/1.5 to ebragg
  VectD allEnergies( const std::vector<const Atom*>& atoms, double lo, double ebragg, double emax )
  {
    VectD e, x;
    if ( lo < ebragg )
      for ( int k = 0; k <= 10; ++k )
        e.push_back( ebragg/1.5*std::pow( 1.5, 0.1*k ) );
    if ( e.empty() || lo < e.front() )
      e.insert( e.begin(), lo );
    if ( e.back() < emax )
      e.push_back( emax );
    for ( auto a : atoms ) {
      x.clear();
      std::set_union( e.begin(), e.end(), std::lower_bound( a->E.begin(), a->E.end(), lo ), a->E.end(), std::back_inserter( x ) );
      e.swap( x );
    }
    e.erase( std::unique( e.begin(), e.end(), []( double p, double q ) { return q - p < 1e-9*q; } ), e.end() );
    return e;
  }

  struct Timing { double xs, sample; };
  Timing timing( const PI::Process& p, const VectD& energies, bool sample )
  {
    auto rng = NC::createBuiltinRNG( 1234 );
    Timing res{ 1e9, 0.0 };
    double sum = 0.0;
    NC::CachePtr cache;
    for ( int rep = 0; rep < 5; ++rep ) {
      const double t0 = now();
      for ( double e : energies )
        sum += p.crossSectionIsotropic( cache, NC::NeutronEnergy{ e } ).dbl();
      res.xs = std::min( res.xs, ( now() - t0 )/energies.size()*1e6 );
    }
    if ( sample ) {
      res.sample = 1e9;
      for ( int rep = 0; rep < 5; ++rep ) {
        const double t0 = now();
        for ( double e : energies )
          sum += p.sampleScatterIsotropic( cache, rng, NC::NeutronEnergy{ e } ).mu.dbl();
        res.sample = std::min( res.sample, ( now() - t0 )/energies.size()*1e6 );
      }
    }
    if ( sum == 0.123 )
      std::printf( "!" );
    return res;
  }

  std::pair<std::size_t,std::size_t> tableSize( const PI::Process& p )
  {
    const auto t = p.createIsoXSTable();
    if ( !t.has_value() )
      return { 0, 0 };
    const auto& E = t.value().E;
    return { E.size(), std::lower_bound( E.begin(), E.end(), 5.0 ) - E.begin() };
  }

  void components( const PI::ProcPtr& p, double scale, std::vector<std::pair<double,PI::ProcPtr>>& out )
  {
    if ( auto c = dynamic_cast<const PI::ProcComposition*>( p.get() ) )
      for ( auto& x : c->components() )
        components( x.process, scale*x.scale, out );
    else if ( !p->isNull() )
      out.emplace_back( scale, p );
  }

  void run( const std::string& cfg, double emax, double ebragg, double reltol )
  {
    const NC::MatCfg mc( cfg );
    const double tload0 = now();
    auto info = NC::FactImpl::createInfo( mc );
    auto orig = NC::FactImpl::createScatter( mc );
    auto origabs = NC::FactImpl::createAbsorption( mc );
    const double tload = now() - tload0;
    const bool verbose = std::getenv( "VERBOSE" );

    // Atoms, with effective temperatures
    std::vector<Atom> atoms;
    for ( auto& c : info->getComposition() ) {
      const NC::AtomData& d = c.atom.data();
      Atom a;
      a.name = d.description( false );
      auto same = std::find_if( atoms.begin(), atoms.end(), [&]( const Atom& o ) { return o.name == a.name; } );
      if ( same != atoms.end() ) {
        same->fraction += c.fraction;
        continue;
      }
      a.Z = d.Z();
      a.A = d.isNaturalElement() ? 0 : d.A();
      a.fraction = c.fraction;
      a.mass = d.averageMassAMU().dbl();
      a.b = d.coherentScatLen();
      a.inc = d.incoherentXS().dbl();
      a.abs = d.captureXS().dbl();
      a.teff = info->getTemperature().dbl();
      for ( auto& di : info->getDynamicInfoList() )
        if ( di->atomData().description( false ) == a.name )
          if ( auto k = dynamic_cast<const NC::DI_ScatKnl*>( di.get() ) ) {
            auto t = NC::DynInfoUtils::extractTeffFromDynInfo( k, NC::VDOS::VDOSLux( 3 ) );
            if ( t.has_value() )
              a.teff = t.value().dbl();
          }
      for ( auto& ai : info->getAtomInfos() )
        if ( ai.atomData().description( false ) == a.name && ai.msd().has_value() )
          a.msd = ai.msd().value();
      atoms.push_back( std::move( a ) );
    }
    // Read files first, since this is not included in the times
    for ( auto& a : atoms )
      Element( a.Z, a.A, Reference{ 1, 1, 1 } );

    // How much of the common factor to use, 0 to 1
    auto part = [&]( double e ) -> VD
    {
      const double L = std::log( 1.5 ), x = std::min( 1.0, std::log( 1.5*e/ebragg )/L );
      if ( !( x > 0.0 ) )
        return {};
      return { x*x*( 3 - 2*x ), x < 1 ? 6*x*( 1 - x )/( L*e ) : 0.0 };
    };
    const bool mono = atoms.size() == 1, crystal = info->isCrystalline();
    double t0 = now(), tthin = 0.0;
    int nvary = 0;
    std::size_t neval = 0;
    std::vector<const Atom*> varying, allvarying; // in Bragg diffraction, and in general
    for ( auto& a : atoms ) {
      a.calculate( emax );
      neval += a.E.size();
      const double t1 = now();
      // Which parts vary?
      const auto v0 = a.constants();
      const std::size_t np = a.E.size();
      double im0 = 0.0;
      {
        std::size_t i = 0;
        im0 = a.at( kThermal, i ).coh.v - v0.coh.v;
      }
      double maxrest = 0.0;
      bool hasrest = false;
      for ( std::size_t i = 0; i < np; ++i ) {
        const double e = a.E[i], tol = tolerance( e ), t = tol*v0.tot.v;
        const auto& v = a.v[i];
        const double share = info->hasAtomMSD() && v.rest.v > 0.2*tol*v.tot.v ? a.elasticShare( e ) : 1.0;
        hasrest = hasrest || v.rest.v*share > 0.2*tol*v.tot.v;
        if ( e < 5.0 )
          maxrest = std::max( maxrest, v.rest.v*share/v.tot.v );
        if ( std::max( { std::fabs( v.tot.v - v0.tot.v ), std::fabs( v.inc.v - v0.inc.v ), std::fabs( v.coh.v - v0.coh.v ) } ) > t )
          a.varies = true;
        // The imaginary part as at 2200 m/s, also when constant, is no reason
        // for several terms
        if ( !a.bvaries && e < ebragg/1.5 && std::fabs( v.coh.v - v0.coh.v - im0 )*( info->hasAtomMSD() ? a.elasticShare( e ) : 1.0 ) > kOwnSums*v0.tot.v )
          a.bvaries = true;
        if ( std::fabs( v.abs.v - v0.abs.v ) > tol*( v0.abs.v + 0.01*v0.tot.v*std::sqrt( e ) ) )
          a.absvaries = true;
      }
      if ( mono )
        a.bvaries = a.varies;
      auto thin = [&]( auto y, auto scale, double y0 )
      {
        return std::move( thinned( a.E, 1, [&]( std::size_t, std::size_t i ) { return y( a.v[i], a.E[i] ); },
                                   [&]( std::size_t, std::size_t i ) { return 0.5*tolerance( a.E[i] )*scale( a.v[i], a.E[i] ); }, &y0 )[0] );
      };
      if ( a.absvaries )
        a.fabs = thin( []( const Values& v, double ) { return v.abs; }, []( const Values& v, double e ) { return v.abs.v + 0.01*v.tot.v*std::sqrt( e ); }, v0.abs.v );
      else
        a.fabs = Cubics::constant( v0.abs.v );
      if ( a.varies ) {
        // Errors of three parts add up in slow scattering, mostly elastic
        auto half = []( const Values& v, double ) { return 0.5*v.tot.v; };
        if ( !crystal )
          a.felas = thin( []( const Values& v, double ) { return v.tot - v.rest; }, half, v0.tot.v );
        else if ( mono || a.bvaries )
          // At low energy, this can be most of the scattering of a crystal
          a.felas = thin( []( const Values& v, double ) { return v.inc; }, []( const Values& v, double ) { return 0.5*( v.inc.v + 0.1*v.tot.v ); }, v0.inc.v );
        else
          // Small changes of coherent scattering are included here instead, up
          // to where the common factor takes over
          a.felas = thin( [&]( const Values& v, double e )
          {
            if ( e > ebragg )
              return v.inc;
            const VD p = part( e ), r = v.inc + VD{ 1.0 - p.v, -p.d }*( v.coh - v0.coh );
            return r.v < 0.0 ? VD{} : r;
          }, half, v0.inc.v );
        a.ftot = thin( []( const Values& v, double ) { return v.tot; }, []( const Values& v, double ) { return v.tot.v; }, v0.tot.v );
        a.frest = hasrest ? thin( []( const Values& v, double ) { return v.rest; }, half, 0.0 ) : Cubics::constant( 0.0 );
        nvary += 1;
        allvarying.push_back( &a );
      }
      if ( a.bvaries )
        varying.push_back( &a );
      tthin += now() - t1;
      if ( verbose )
        std::printf( "  %-5s Teff=%.1fK resonances %zu varies %d/%d/%d points %zu abs %zu elas %zu tot %zu rest %zu (moved from elastic to inelastic below 5 eV: up to %.2g%%)\n", a.name.c_str(),
                     a.teff, a.npoles, a.varies, a.bvaries, a.absvaries, np, a.fabs.E.size(), a.felas.E.size(), a.ftot.E.size(),
                     a.frest.E.size(), 100*maxrest );
    }
    const double tatoms = now() - t0;

    // Processes
    double tbragg = 0.0, tprod = 0.0, tbase = 0.0;
    std::vector<ScaledSum::Term> terms;
    const Cubics unity = Cubics::constant( 1.0 );
    const std::size_t n = atoms.size();
    const std::string nobragg = ";coh_elas=0", noincel = ";incoh_elas=0", noinel = ";inelas=0";
    auto create = [&]( const std::string& s ) { return NC::FactImpl::createScatter( NC::MatCfg( cfg + s ), NC::FactImpl::NoUnusedCheck_t() ); };
    auto addTerms = [&]( const PI::ProcPtr& p, const Cubics& f, const std::shared_ptr<const PI::Process>& other = nullptr, const Cubics& g = {} )
    {
      std::vector<std::pair<double,PI::ProcPtr>> c;
      components( p, 1.0, c );
      for ( auto& x : c ) {
        ScaledSum::Term t;
        t.proc = x.second.getsp();
        t.factor = f;
        for ( auto& y : t.factor.c )
          y *= x.first;
        t.factor.below *= x.first;
        t.factor.above *= x.first;
        if ( other && !g.isConstant() ) {
          t.other = other;
          t.otherfactor = g;
        }
        terms.push_back( std::move( t ) );
      }
    };
    std::size_t nterms = 0;
    double tsample[2] = { 0, 0 };
    ScaledSum::Components c;
    components( orig, 1.0, c );
    PI::ProcPtr scat = orig, bragg0 = orig, bragg1 = orig;
    if ( nvary ) {
      std::vector<std::pair<double,double>> rest, brest;
      bool anyrest = false;
      for ( auto& a : atoms ) {
        rest.emplace_back( a.varies ? 0.0 : a.b, a.varies ? 0.0 : a.inc );
        brest.emplace_back( a.bvaries ? 0.0 : a.b, 0.0 );
        anyrest = anyrest || !a.bvaries;
      }
      for ( std::size_t i = 0; i < n; ++i ) {
        if ( !atoms[i].varies )
          continue;
        std::vector<std::pair<double,double>> unit( n, { 0.0, 0.0 } );
        unit[i].second = 1.0;
        // The share of scattering which is only inelastic is what would be
        // elastic, if atoms did not move while they scatter
        const auto db = atomdb( atoms, unit );
        const PI::ProcPtr elas = create( nobragg + noinel + db );
        addTerms( create( nobragg + noincel + db ), atoms[i].ftot, elas->isNull() ? nullptr : elas.getsp(), atoms[i].frest );
        if ( !elas->isNull() )
          addTerms( elas, atoms[i].felas );
      }
      if ( nvary < (int)n )
        addTerms( create( ( crystal ? nobragg : "" ) + atomdb( atoms, rest ) ), unity );
      // Beyond the limit, Bragg diffraction of compounds has a common factor.
      // With many planes, the cross section is the sum over the atoms of
      // b^2/msd (at a given energy), so this factor gives it the right size.
      double bsum = 0.0;
      for ( auto& a : atoms )
        bsum += a.fraction*k4Pi*a.b*a.b/a.msd;
      struct Common { VD factor; double scale; };
      std::vector<std::size_t> idx( n );
      std::vector<Values> now_v( n );
      for ( std::size_t i = 0; i < n; ++i )
        now_v[i] = atoms[i].constants();
      auto update = [&]( double e )
      {
        for ( std::size_t i = 0; i < n; ++i )
          if ( atoms[i].varies )
            now_v[i] = atoms[i].at( e, idx[i] );
      };
      auto common = [&]
      {
        Common c{ VD{}, 0.0 };
        for ( std::size_t i = 0; i < n; ++i ) {
          const double w = atoms[i].fraction/( atoms[i].msd*bsum );
          c.factor += w*now_v[i].coh;
          c.scale += w*now_v[i].tot.v;
        }
        return c;
      };
      if ( crystal && mono ) {
        t0 = now();
        const auto& a = atoms[0];
        const double y0 = 0.01*a.b*a.b;
        nterms = 1;
        auto f = thinned( a.E, 1, [&]( std::size_t, std::size_t i ) { return 0.01/k4Pi*a.v[i].coh; },
                          [&]( std::size_t, std::size_t i ) { return 0.5*tolerance( a.E[i] )*0.005/k4Pi*a.v[i].tot.v; }, &y0 );
        tbragg += now() - t0;
        bragg1 = create( noincel + noinel + atomdb( atoms, { { 10.0, 0.0 } } ) );
        addTerms( bragg1, f[0] );
      } else if ( crystal && varying.empty() ) {
        t0 = now();
        const VectD E = allEnergies( allvarying, ebragg/1.5, ebragg, emax );
        std::vector<VD> y;
        VectD s;
        for ( double e : E ) {
          update( e );
          const auto c = common();
          const VD p = part( e );
          y.push_back( VD{ 1.0 - p.v, -p.d } + p*c.factor );
          s.push_back( 0.5*0.5*tolerance( e )*( 1.0 - p.v + p.v*c.scale ) );
        }
        const double y0 = 1.0;
        auto f = thinned( E, 1, [&]( std::size_t, std::size_t i ) { return y[i]; }, [&]( std::size_t, std::size_t i ) { return s[i]; }, &y0 );
        tbragg += now() - t0;
        // The one in the scattering process, if it is there with weight 1
        PI::ProcPtr bragg = create( noincel + noinel );
        for ( auto& x : c )
          if ( x.first == 1.0 && !std::strcmp( x.second->name(), bragg->name() ) )
            bragg = x.second;
        addTerms( bragg, f[0] );
      } else if ( crystal ) {
        // Tables of the terms from diffraction with 1, 2 or no elements, with
        // scattering lengths of 100 fm to avoid the lower limit on |F|^2
        auto bragg = [&]( const std::vector<std::pair<double,double>>& v )
        {
          auto p = create( noincel + noinel + atomdb( atoms, v ) );
          if ( p->isNull() ) {
            IsoXSTable t;
            t.E = { 1.0, 2.0 };
            return t;
          }
          return std::move( p->createIsoXSTable().value() );
        };
        const std::size_t nv = varying.size(), ng = nv + anyrest;
        auto values = [&]( std::size_t g, std::size_t h )
        {
          std::vector<std::pair<double,double>> v( n, { 0.0, 0.0 } );
          for ( std::size_t i = 0; i < n; ++i )
            for ( auto k : { g, h } )
              v[i].first = std::max( v[i].first, k < nv ? ( &atoms[i] == varying[k] ? 10.0 : 0.0 ) : 0.0 );
          if ( anyrest && ( g == nv || h == nv ) )
            for ( std::size_t i = 0; i < n; ++i )
              if ( !atoms[i].bvaries )
                v[i].first = 10.0*brest[i].first;
          return v;
        };
        std::vector<IsoXSTable> tab;
        for ( std::size_t g = 0; g < ng; ++g )
          tab.push_back( bragg( values( g, g ) ) );
        const Cubics minus = Cubics::constant( -1.0 );
        for ( std::size_t g = 0; g < ng; ++g )
          for ( std::size_t h = g + 1; h < ng; ++h ) {
            const auto t = bragg( values( g, h ) );
            tab.push_back( sumOfProducts( { { &t, &unity }, { &tab[g], &minus }, { &tab[h], &minus } }, 1.0 ) );
          }
        nterms = tab.size();
        t0 = now();
        const VectD E = allEnergies( allvarying, 1e-5, ebragg, emax );
        std::vector<VD> y( nterms*E.size() );
        VectD s( nterms*E.size() );
        std::vector<std::size_t> which;
        for ( auto a : varying )
          which.push_back( a - atoms.data() );
        for ( std::size_t m = 0; m < E.size(); ++m ) {
          const double e = E[m], tol = 0.5*tolerance( e );
          update( e );
          const VD p = part( e ), q{ 1.0 - p.v, -p.d };
          Common c{ VD{}, 0.0 };
          if ( p.v > 0.0 )
            c = common();
          const VD factor = p*c.factor;
          auto b0 = [&]( std::size_t g ) { return g < nv ? varying[g]->b : 1.0; };
          std::size_t k = 0;
          auto add = [&]( std::size_t g, std::size_t h )
          {
            const double b = b0( g )*b0( h );
            VD f = b*factor;
            double sc = p.v*c.scale*std::fabs( b );
            if ( q.v > 0.0 ) {
              const VD one{ 1.0, 0.0 };
              const VD gr = g < nv ? now_v[which[g]].re : one, hr = h < nv ? now_v[which[h]].re : one;
              const VD gi = g < nv ? now_v[which[g]].im : VD{}, hi = h < nv ? now_v[which[h]].im : VD{};
              f += q*( gr*hr + gi*hi );
              sc += q.v*std::sqrt( ( g < nv ? now_v[which[g]].tot.v/k4Pi : 1.0 )*( h < nv ? now_v[which[h]].tot.v/k4Pi : 1.0 ) );
            }
            y[nterms*m+k] = 0.01*f;
            s[nterms*m+k++] = 0.005*sc*tol;
          };
          for ( std::size_t g = 0; g < ng; ++g )
            add( g, g );
          for ( std::size_t g = 0; g < ng; ++g )
            for ( std::size_t h = g + 1; h < ng; ++h )
              add( g, h );
        }
        const auto factors = thinned( E, nterms, [&]( std::size_t k, std::size_t i ) { return y[nterms*i+k]; },
                                      [&]( std::size_t k, std::size_t i ) { return s[nterms*i+k]; } );
        auto sp = NC::makeSO<BraggSum>( tab, factors );
        tbragg += now() - t0;
        if ( verbose )
          std::printf( "    Bragg terms %zu edges %zu -> table %zu/%zu\n", sp->nTerms(), sp->nEdges(), tableSize( *sp ).first, tableSize( *sp ).second );
        addTerms( sp, unity );
        bragg1 = PI::ProcPtr( sp );
      }
      // The sum replaces the one of NCrystal
      {
        tbase = 1e9;
        for ( int rep = 0; rep < 3; ++rep ) {
          const double t1 = now();
          std::vector<IsoXSTable> tab;
          std::vector<std::pair<double,const IsoXSTable*>> in;
          for ( auto& x : c )
            tab.push_back( std::move( x.second->createIsoXSTable().value() ) );
          for ( std::size_t i = 0; i < c.size(); ++i )
            in.emplace_back( c[i].first, &tab[i] );
          const NC::IsoXSEvaluator ev( NC::mergeIsoXSTables( in ) );
          tbase = std::min( tbase, now() - t1 );
        }
        if ( c.size() < 2 )
          tbase = 0.0;
      }
      tprod = 1e9;
      for ( int rep = 0; rep < 3; ++rep ) {
        auto copy = terms;
        const double t1 = now();
        scat = nterms > 1 ? NC::makeSO<ScaledSum>( std::move( copy ), reltol ) : NC::makeSO<ScaledSum>( std::move( copy ), reltol, orig.getsp(), c );
        tprod = std::min( tprod, now() - t1 );
      }
    }
    // Absorption
    IsoXSTable abstab;
    t0 = now();
    if ( std::any_of( atoms.begin(), atoms.end(), []( const Atom& a ) { return a.absvaries; } ) ) {
      // The tables have no 1/v law above their last energy, so this is 20 MeV
      const IsoXSTable one = []{ IsoXSTable t; t.E = { 1.0, 2e7 }; t.q = { 1.0, 0, 0, 0 }; t.tail[0] = 1.0; t.tail[2] = std::sqrt( 2e7 ); return t; }();
      std::vector<Cubics> f;
      std::vector<std::pair<const IsoXSTable*,const Cubics*>> in;
      for ( auto& a : atoms ) {
        Cubics c = a.fabs;
        for ( auto& x : c.c )
          x *= a.fraction;
        c.below *= a.fraction;
        c.above *= a.fraction;
        f.push_back( std::move( c ) );
      }
      for ( auto& c : f )
        in.emplace_back( &one, &c );
      const NC::IsoXSEvaluator ev( sumOfProducts( in, reltol ) );
      abstab = NC::cloneIsoXSTable( ev.table() );
    }
    const double tabs = now() - t0;

    // Results
    std::string file = cfg.substr( 0, cfg.find( ".ncmat" ) );
    const auto s0 = tableSize( *orig ), s1 = tableSize( *scat );
    std::string names;
    for ( auto a : varying )
      names += ( names.empty() ? "" : "," ) + a->name;
    if ( names.empty() )
      names = nvary ? "(factor)" : "-";
    VectD low, high;
    double elast = emax;
    for ( auto& a : atoms )
      elast = std::max( elast, a.end.last() );
    auto rng = NC::createBuiltinRNG( 99 );
    for ( int i = 0; i < 200000; ++i ) {
      low.push_back( 1e-3*std::pow( 5000., rng->generate() ) );
      high.push_back( 1e-3*std::pow( emax/1e-3, rng->generate() ) );
    }
    // Precision: against the curves without cubics, times the original processes
    double err[2] = { 0, 0 }, effect[2] = { 0, 0 };
    NC::CachePtr c0, c1;
    NC::Optional<NC::IsoXSEvaluator> evabs;
    if ( !abstab.E.empty() )
      evabs.emplace( NC::cloneIsoXSTable( abstab ) );
    if ( nvary ) {
      for ( int i = 0; i < 400; ++i ) {
        const double e = high[i];
        const double x0 = orig->crossSectionIsotropic( c0, NC::NeutronEnergy{ e } ).dbl();
        const double x1 = scat->crossSectionIsotropic( c1, NC::NeutronEnergy{ e } ).dbl();
        effect[e>5] = std::max( effect[e>5], std::fabs( x1/x0 - 1 ) );
      }
      // At a fixed energy, the full calculation is NCrystal's own with the
      // atom data replaced by the values at that energy. The imaginary parts
      // of b add their own diffraction, |sum Re(b)...|^2+|sum Im(b)...|^2
      // (average of each plane and the opposite one).
      const int ncheck = std::getenv( "NCHECK" ) ? std::atoi( std::getenv( "NCHECK" ) ) : 0;
      VectD echeck( high.begin(), high.begin() + ncheck );
      for ( int i = 0; elast > emax && i < ncheck; ++i )
        echeck.push_back( emax*std::pow( elast/emax, rng->generate() ) );
      std::vector<Element> full;
      if ( ncheck ) {
        VectD x;
        for ( auto& a : atoms ) {
          full.emplace_back( a.Z, a.A, Reference{ a.b, a.inc, a.abs } );
          const auto& c = a.ftot;
          for ( std::size_t i = 1; a.varies && i + 1 < c.E.size(); ++i )
            if ( ( c( c.E[i] ) - c( c.E[i-1] ) )*( c( c.E[i+1] ) - c( c.E[i] ) ) < 0.0 )
              x.push_back( c.E[i] );
        }
        std::sort( x.begin(), x.end() );
        for ( int i = 0; !x.empty() && i < ncheck; ++i )
          echeck.push_back( x[( i*x.size() )/ncheck] );
      }
      for ( double e : echeck ) {
        std::vector<std::pair<double,double>> v, w;
        double bound = 0.0, absorption = 0.0;
        for ( std::size_t i = 0; i < n; ++i ) {
          auto& a = atoms[i];
          const auto x = !a.varies ? a.constants() : e >= emax ? a.end( e ) : a.end.fade( full[i].direct( a.teff, e ), e );
          v.emplace_back( x.re.v, x.inc.v + x.rest.v );
          w.emplace_back( x.im.v, 0.0 );
          bound += a.fraction*x.tot.v;
          absorption += a.fraction*x.abs.v/std::sqrt( e );
        }
        auto xs = [&]( const PI::ProcPtr& p )
        {
          NC::CachePtr c;
          return p->isNull() ? 0.0 : p->crossSectionIsotropic( c, NC::NeutronEnergy{ e } ).dbl();
        };
        // The second term has the inelastic part of the imaginary parts too
        const double x0 = xs( create( atomdb( atoms, v ) ) ) + xs( create( atomdb( atoms, w ) ) );
        const double x1 = xs( scat );
        err[e>5] = std::max( err[e>5], std::fabs( x1 - x0 )/std::max( x0, 0.1*bound ) );
        if ( evabs.has_value() )
          err[e>5] = std::max( err[e>5], std::fabs( evabs.value().eval( e ) - absorption )/( absorption + 0.01*bound ) );
        if ( verbose )
          std::printf( "    check at %.5g eV: %.8g b, expected %.8g b, ratio-1 = %.2g\n", e, x1, x0, x1/x0-1 );
      }
    }
    if ( const char* file = std::getenv( "DUMP" ) ) {
      std::ofstream out( file );
      NC::CachePtr c[3];
      const int nout = 5000;
      for ( int i = 0; i < nout; ++i ) {
        const double e = 1e-4*std::pow( elast/1e-4, i/( nout - 1.0 ) );
        const double a0 = origabs->crossSectionIsotropic( c[2], NC::NeutronEnergy{ e } ).dbl();
        out << e << ' ' << orig->crossSectionIsotropic( c[0], NC::NeutronEnergy{ e } ).dbl()
            << ' ' << scat->crossSectionIsotropic( c[1], NC::NeutronEnergy{ e } ).dbl()
            << ' ' << a0 << ' ' << ( evabs.has_value() ? evabs.value().eval( e ) : a0 ) << '\n';
      }
    }
    const bool fast = std::getenv( "NOTIMING" );
    if ( !fast && nterms ) {
      bragg0 = create( noincel + noinel );
      VectD en;
      for ( int i = 0; i < 100000; ++i )
        en.push_back( 1e-2*std::pow( 500., rng->generate() ) );
      tsample[0] = timing( *bragg0, en, true ).sample;
      tsample[1] = timing( *bragg1, en, true ).sample;
    }
    const Timing ti0 = fast ? Timing{} : timing( *orig, low, true ), ti1 = !nvary || fast ? ti0 : timing( *scat, low, true );
    const Timing h0 = fast ? Timing{} : timing( *orig, high, false ), h1 = !nvary || fast ? h0 : timing( *scat, high, false );
    std::printf( "%-34s %-10s %2zu | table %5zu/%-5zu -> %5zu/%-5zu abs %5zu | extra ms %6.2f = curves %.2f (%zu energies, %.2f selecting) bragg %.2f sum %.2f-%.2f abs %.2f | ns low %5.1f->%5.1f"
                 " high %5.1f->%5.1f scat %5.0f->%5.0f bragg %4.0f->%4.0f | effect %.1e %.1e error %.1e %.1e | load %.1f\n",
                 file.c_str(), names.c_str(), nterms, s0.first, s0.second, s1.first, s1.second, abstab.E.size(),
                 tatoms+tbragg+tprod-tbase+tabs, tatoms, neval, tthin, tbragg, tprod, tbase, tabs, ti0.xs, ti1.xs, h0.xs, h1.xs, ti0.sample, ti1.sample, tsample[0], tsample[1], effect[0], effect[1], err[0], err[1], tload );
    std::fflush( stdout );
  }
}

int main( int argc, char** argv )
{
  if ( argc < 5 ) {
    std::printf( "Usage: materials <emax> <ebragg> <reltol> <cfg-string> [<cfg-string>...]\n" );
    return 1;
  }
  int bad = 0;
  for ( int i = 4; i < argc; ++i )
    try {
      run( argv[i], std::atof( argv[1] ), std::atof( argv[2] ), std::atof( argv[3] ) );
    } catch ( std::exception& e ) {
      std::printf( "%s FAILED: %s\n", argv[i], e.what() );
      ++bad;
    }
  return bad ? 1 : 0;
}
