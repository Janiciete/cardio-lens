"""CL-009D detectors isolating two boundaries from downstream validation."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cardiolens import fidelity
from cardiolens.acquisition import AcquisitionConfig
from cardiolens.resampling import ResampledWaveform
from cardiolens.waveforms import Waveform


class MetricGuardTests(unittest.TestCase):
    def test_nonfinite_guard(self):
        # Fraction conversion downstream can independently reject NaN.
        fidelity._voltage(np.zeros((2, 1)))
        for invalid in (np.nan, np.inf, -np.inf):
            with self.assertRaisesRegex(ValueError, "finite", msg="nonfinite voltage accepted"):
                fidelity._voltage(np.array([[0.0], [invalid]]))

    def test_combined_cancellation(self):
        # Isolate the combination rule. Inject A=0 at the CL-007 boundary.
        # X and the real eight-bit ADC's Q both equal half a step.
        src = Waveform(np.full((5000, 12), 10/256))
        native = ResampledWaveform(np.zeros((2500, 1)), ("II",), 250)
        with patch.object(fidelity, "resample_waveform", return_value=native) as resample:
            result = fidelity.measure_fidelity(src, AcquisitionConfig(("II",), 250, 8))
        resample.assert_called_once()
        self.assertEqual(result.sampling.full.bias_mv, -10/256)
        self.assertEqual(result.common_adc.full.bias_mv, 10/256)
        self.assertEqual(result.combined.full.rmse_mv, 0.0, "stage cancellation")
