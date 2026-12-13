import unittest
from pathlib import Path
import tempfile
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import apply_audio, apply_mouse

class OverlayTests(unittest.TestCase):
    def test_audio_probe_and_fallback_are_injected(self):
        patches = "\n".join(new for _,_,new in apply_audio.PATCHES)
        self.assertIn("automaticAudio", patches)
        self.assertIn("awaitStartupSink()", patches)
        self.assertIn('audioDriver = "alsa-reflector"', patches)
        self.assertIn('envVars.remove("PULSE_SERVER")', patches)
        self.assertIn("pa_context_get_sink_info_by_name", apply_audio.NATIVE_PROBE)
    def test_mouse_default_and_persistence(self):
        patches = "\n".join(new for _,_,new in apply_mouse.PATCHES)
        self.assertIn('getExtra("winedRelativeMouse", "1")', patches)
        self.assertIn('container.saveData()', patches)
        self.assertIn('ensurePointerCapture("initial-setup")', patches)
    def test_mouse_overlay_on_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for relative, old, new in apply_mouse.PATCHES:
                p=root/relative
                p.parent.mkdir(parents=True,exist_ok=True)
                count=2 if old.startswith("                container.setRelativeMouseMovement") else 1
                with p.open("a") as out:
                    out.write((old+"\n")*count)
            apply_mouse.apply_mouse(root)
            for relative,old,new in apply_mouse.PATCHES:
                self.assertIn(new,(root/relative).read_text())

if __name__=="__main__":
    unittest.main()
