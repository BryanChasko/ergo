# scratch fixture only: assert the single-venue collapse branch in draw_day draws its label.
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()
old_def = "def test_single_venue_dot_label_collapses_to_count():"
new_def = "def test_single_venue_dot_label_collapses_to_count(monkeypatch):"
if src.count(old_def) != 1:
    sys.exit("test def not found once")
src = src.replace(old_def, new_def, 1)
old_draw = "    image = daymaps.draw_day(\"2026-11-30\", held, venues, mosaic, origin)\n"
head, sep, body = src.partition(new_def)
if not sep or body.count(old_draw) != 1:
    sys.exit("draw call not found once inside the named test")
record = '''    from PIL import ImageDraw as _ImageDraw
    drawn_texts = []
    original_text = _ImageDraw.ImageDraw.text

    def recording_text(self, xy, text, *args, **kwargs):
        drawn_texts.append(text)
        return original_text(self, xy, text, *args, **kwargs)

    monkeypatch.setattr(_ImageDraw.ImageDraw, "text", recording_text)
'''
body = body.replace(old_draw, record + old_draw, 1)
src = head + sep + body
tail_anchor = '        "MGM Grand": ["1 08:30 AAA110", "2 08:31 AAA111", "3 08:32 AAA112"],\n    }\n'
if src.count(tail_anchor) != 1:
    sys.exit("tail anchor not found once")
src = src.replace(tail_anchor, tail_anchor + '    # scratch fixture: the collapse branch must have drawn its count label\n    assert "3 sessions, numbered at right" in drawn_texts\n', 1)
open(path, "w", encoding="utf-8").write(src)
print("fixture written")
