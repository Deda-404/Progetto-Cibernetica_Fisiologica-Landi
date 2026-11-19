"""Exercise the Streamlit app through its optional UI test harness."""

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

from identification.objective import ROOT


def test_streamlit_default_and_exploratory_group(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not app.exception
    assert not app.error
    assert app.metric[2].value == "+6.69 kg"
    assert any("Visite" in caption.value or "medie osservate" in caption.value for caption in app.caption)
    app.selectbox(key="protocol").select("S07-C").run()
    assert not app.exception
    assert not app.error
    assert app.metric[2].value == "+16.74 kg"
    app.number_input(key="M09:S07-C:weight").set_value(110.0)
    app.button[0].click().run()
    assert not app.exception
    assert not app.error
    assert any("Scenario esplorativo" in caption.value for caption in app.caption)
