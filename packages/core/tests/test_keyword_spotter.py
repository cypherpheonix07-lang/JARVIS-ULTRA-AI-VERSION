import numpy as np
import pytest
from jarvis_core.wakeword.keyword_spotter import dtw_distance, TemplateWakeword, KeywordSpotter, WakeEvent

def test_dtw_simple():
    a = np.array([[0.0], [1.0], [0.0]])
    b = np.array([[0.0], [1.0], [0.0]])
    d = dtw_distance(a, b)
    assert d == pytest.approx(0.0)

def test_template_save_load(tmp_path):
    t = TemplateWakeword(name="test", mfcc_templates=[np.random.randn(10, 13)])
    p = tmp_path / "tpl.npz"
    t.save(str(p))
    t2 = TemplateWakeword.load(str(p))
    assert t2.name == "test"
    assert len(t2.templates) == 1
