"""Verification against independent analytical limits, not plant validation."""
import unittest
import numpy as np
from ccro_simulator import InitialState,Interval,simulate
from ccro_simulator.membrane import (MembraneParameters,solution_diffusion,
    PerfectRejectionFilmParameters,perfect_rejection_film)
from ccro_simulator.operation import Mode
from ccro_simulator.pump import hydraulic_power_w

def interval(**changes):
    x=dict(duration_s=100.,mode=Mode.FILTRATION,feed_flow_m3_s=.001,feed_concentration_kg_m3=1.,discharge_flow_m3_s=0.,recirculation_flow_m3_s=.01,discharge_concentration_kg_m3=None,well_mixed_discharge=True,permeate_flow_m3_s=.001,permeate_concentration_kg_m3=0.)
    x.update(changes);return Interval(**x)

class ConservationTests(unittest.TestCase):
    def test_constant_volume_exact_salt_accumulation(self):
        r=simulate(InitialState(1.,2.),[interval()])
        self.assertAlmostEqual(r['volume_m3'][-1],1.,places=10)
        self.assertAlmostEqual(r['salt_mass_kg'][-1],2.1,places=10)
        self.assertAlmostEqual(r['cumulative_permeate_m3'][-1],.1,places=10)
        self.assertLess(np.max(abs(r['salt_balance_residual_kg'])),1e-9)
    def test_variable_volume_with_specified_salt_flux(self):
        # Both boundary balances are linear for externally specified concentrations.
        step=interval(feed_flow_m3_s=.003,feed_concentration_kg_m3=2.,permeate_flow_m3_s=.001,permeate_concentration_kg_m3=.2,discharge_flow_m3_s=.0005,well_mixed_discharge=False,discharge_concentration_kg_m3=3.)
        r=simulate(InitialState(1.,1.),[step]); self.assertAlmostEqual(r['volume_m3'][-1],1.15,places=10)
        self.assertAlmostEqual(r['salt_mass_kg'][-1],1.43,places=10)
        self.assertLess(np.max(abs(r['water_balance_residual_m3'])),1e-9)
    def test_mixed_drainage_exact_exponential(self):
        r=simulate(InitialState(1.,2.),[interval(feed_flow_m3_s=.001,feed_concentration_kg_m3=1.,permeate_flow_m3_s=0.,discharge_flow_m3_s=.001)])
        self.assertAlmostEqual(r['concentration_kg_m3'][-1],1+np.exp(-.1),places=8)
    def test_internal_recycle_cancels_and_modes_change(self):
        a=simulate(InitialState(1.,2.),[interval(),interval(mode=Mode.DRAINAGE,recirculation_flow_m3_s=0.)]);b=simulate(InitialState(1.,2.),[interval(recirculation_flow_m3_s=999),interval(mode=Mode.DRAINAGE,recirculation_flow_m3_s=999)])
        np.testing.assert_allclose(a['salt_mass_kg'],b['salt_mass_kg'],rtol=1e-9,atol=1e-10)
        self.assertEqual(a['mode'][-1],'drainage');self.assertEqual(len(a['time_s']),201)
        self.assertTrue(np.all(np.diff(a['time_s'])>0))
    def test_explicit_inputs_and_physical_failure(self):
        with self.assertRaises(ValueError): interval(discharge_concentration_kg_m3=None,well_mixed_discharge=False)
        with self.assertRaises(ValueError): simulate(InitialState(.001,1),[interval(feed_flow_m3_s=0,permeate_flow_m3_s=.001,duration_s=10)])
        with self.assertRaises(ValueError): simulate(InitialState(1,.01),[interval(feed_flow_m3_s=0,permeate_flow_m3_s=.001,permeate_concentration_kg_m3=100)])
    def test_membrane_closure(self):
        par=MembraneParameters(5.,1e-11,2e-8,8e4);out=solution_diffusion(par,2e6,2.)
        self.assertAlmostEqual(out.salt_flux_kg_m2_s,out.water_flux_m_s*out.permeate_salt_concentration_kg_m3,places=13)
        self.assertAlmostEqual(out.water_flux_m_s,par.water_permeance_m_per_pa_s*(2e6-par.osmotic_coefficient_pa_m3_per_kg*(2.-out.permeate_salt_concentration_kg_m3)),places=13)
        self.assertGreater(out.permeate_flow_m3_s,0)
    def test_membrane_in_simulation(self):
        p=MembraneParameters(5.,1e-11,2e-8,8e4)
        x=interval(membrane=p,membrane_pressure_difference_pa=2e6,membrane_interface_concentration_kg_m3=2.,permeate_flow_m3_s=None,permeate_concentration_kg_m3=None)
        r=simulate(InitialState(1.,2.),[x]);self.assertGreater(r['cumulative_permeate_m3'][-1],0)
    def test_coupled_film_physical_response_and_equation(self):
        p=PerfectRejectionFilmParameters(2.,1e-11,8e4,5e-5)
        low=perfect_rejection_film(p,1e6,1.)
        high=perfect_rejection_film(p,2e6,1.)
        salty=perfect_rejection_film(p,1e6,2.)
        self.assertGreater(high.permeate_flow_m3_s,low.permeate_flow_m3_s)
        self.assertLess(salty.permeate_flow_m3_s,low.permeate_flow_m3_s)
        self.assertGreater(salty.osmotic_pressure_difference_pa,low.osmotic_pressure_difference_pa)
        self.assertAlmostEqual(low.interface_concentration_kg_m3, np.exp(low.water_flux_m_s/p.mass_transfer_coefficient_m_s), places=10)
        self.assertAlmostEqual(low.water_flux_m_s,p.water_permeance_m_per_pa_s*(1e6-low.osmotic_pressure_difference_pa),places=14)
        self.assertEqual(perfect_rejection_film(p,8e4,1.).permeate_flow_m3_s,0.)
        self.assertAlmostEqual(perfect_rejection_film(p,1e6,0.).water_flux_m_s,1e-5,places=14)

    def test_area_permeance_mass_transfer_symmetry(self):
        a=PerfectRejectionFilmParameters(2.,1e-11,8e4,5e-5)
        b=PerfectRejectionFilmParameters(4.,.5e-11,8e4,2.5e-5)
        x=perfect_rejection_film(a,1e6,1.)
        y=perfect_rejection_film(b,1e6,1.)
        self.assertAlmostEqual(x.permeate_flow_m3_s,y.permeate_flow_m3_s,places=14)
        self.assertAlmostEqual(x.interface_concentration_kg_m3,y.interface_concentration_kg_m3,places=10)

    def test_coupled_loop_feedback_and_conservation(self):
        p=PerfectRejectionFilmParameters(2.,1e-11,8e4,5e-5)
        x=interval(feed_flow_m3_s=0.,discharge_flow_m3_s=0.,duration_s=600.,
            membrane=p,membrane_pressure_difference_pa=1e6,
            membrane_interface_concentration_kg_m3=None,permeate_flow_m3_s=None,
            permeate_concentration_kg_m3=None)
        r=simulate(InitialState(.1,1.),[x]); self.assertLess(r['volume_m3'][-1],.1)
        self.assertGreater(r['concentration_kg_m3'][-1],1.)
        self.assertLess(r['permeate_flow_m3_s'][-1],r['permeate_flow_m3_s'][0])
        np.testing.assert_allclose(r['salt_mass_kg'],.1,atol=1e-10)
        self.assertLess(np.max(abs(r['water_balance_residual_m3'])),1e-10)
        self.assertAlmostEqual(.1-r['volume_m3'][-1],r['cumulative_permeate_m3'][-1],places=10)
        self.assertGreater(np.ptp(r['permeate_flow_m3_s']),0.)

    def test_coupled_tolerance_convergence(self):
        p=PerfectRejectionFilmParameters(2.,1e-11,8e4,5e-5)
        x=interval(feed_flow_m3_s=0.,duration_s=600.,membrane=p,
            membrane_pressure_difference_pa=1e6,membrane_interface_concentration_kg_m3=None,
            permeate_flow_m3_s=None,permeate_concentration_kg_m3=None)
        loose=simulate(InitialState(.1,1.),[x],rtol=1e-7,atol=1e-10)
        tight=simulate(InitialState(.1,1.),[x],rtol=1e-10,atol=1e-13)
        np.testing.assert_allclose(loose['volume_m3'],tight['volume_m3'],rtol=1e-7,atol=1e-10)
        np.testing.assert_allclose(loose['concentration_kg_m3'],tight['concentration_kg_m3'],rtol=1e-7)

    def test_coupled_interval_pressure_change_and_inputs(self):
        p=PerfectRejectionFilmParameters(2.,1e-11,8e4,5e-5)
        common=dict(feed_flow_m3_s=0.,discharge_flow_m3_s=0.,duration_s=50.,membrane=p,membrane_interface_concentration_kg_m3=None,permeate_flow_m3_s=None,permeate_concentration_kg_m3=None)
        a=interval(**common,membrane_pressure_difference_pa=1e6)
        b=interval(**common,membrane_pressure_difference_pa=2e6)
        r=simulate(InitialState(.1,1.),[a,b]);self.assertGreater(r['permeate_flow_m3_s'][101],r['permeate_flow_m3_s'][100])
        with self.assertRaises(ValueError): interval(**{**common,'membrane_interface_concentration_kg_m3':1.},membrane_pressure_difference_pa=1e6)

    def test_pump_power(self):
        self.assertAlmostEqual(hydraulic_power_w(.001,100000,200000),100.)
        with self.assertRaises(ValueError):hydraulic_power_w(.001,200000,100000)

if __name__=='__main__':unittest.main()
