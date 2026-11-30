"""Pynite's analysis code must not need matplotlib, which is only used for plotting.

This keeps matplotlib optional for applications that never plot (e.g. bundled or headless builds).
"""

import subprocess
import sys
import textwrap


def test_analysis_runs_without_matplotlib():
    script = textwrap.dedent("""
        import sys
        sys.modules['matplotlib'] = None  # Any 'import matplotlib...' now raises ImportError

        from Pynite import FEModel3D

        model = FEModel3D()
        model.add_material('Steel', 200e6, 77e6, 0.3, 1e-9)
        model.add_section('S', 190e-4, 5500e-8, 16000e-8, 120e-8)
        for name, x, y in [('B1', 0, 0), ('T1', 0, 4), ('B2', 8, 0), ('T2', 8, 4)]:
            model.add_node(name, x, y, 0)
        model.add_member('C1', 'B1', 'T1', 'Steel', 'S')
        model.add_member('C2', 'B2', 'T2', 'Steel', 'S')
        model.add_member('V', 'T1', 'T2', 'Steel', 'S')
        for name in ('B1', 'B2'):
            model.def_support(name, True, True, True, True, True, True)
        model.add_member_dist_load('V', 'FY', -12.5, -12.5, case='D')
        model.add_node_load('T1', 'FX', 10, case='D')
        model.add_load_combo('1.0D', {'D': 1.0})

        model.analyze_linear(log=False)
        model.members['V'].max_moment('Mz', '1.0D')
        model.analyze_PDelta(log=False)
        model.members['V'].max_moment('Mz', '1.0D')
        model.analyze_modal(num_modes=3, mass_combo_name='1.0D', gravity=9.81, log=False)
        assert 'matplotlib.pyplot' not in sys.modules
    """)

    result = subprocess.run([sys.executable, '-c', script], capture_output=True, text=True)

    assert result.returncode == 0, result.stderr
