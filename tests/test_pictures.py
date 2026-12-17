# Vidya Open: unit tests for the D59c picture safety checks.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only.
from vidya.maths import svg
from vidya.svg_check import check_svg, run
from vidya.subjects.pictures import txt


def test_good_picture_passes():
    assert check_svg(svg.fraction_bar(3, 4), "What fraction is 3 out of 4?") == []


def test_ampersand_in_label_is_escaped():
    assert "&amp;" in txt(10, 10, "vegetables & fruit")


def test_broken_pictures_are_caught():
    assert check_svg("<svg><rect></svg>")[0].startswith("not valid XML")
    assert "missing or broken viewBox" in check_svg('<svg xmlns="http://www.w3.org/2000/svg"><title>x</title></svg>')
    assert any(e.startswith("no <title>") for e in check_svg('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"></svg>'))
    assert any(e.startswith("bad number") for e in check_svg('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10" aria-label="a"><title>a</title><circle r="NaN"/></svg>'))


def test_a_new_number_only_in_the_picture_fails():
    s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10" aria-label="9 apples"><title>9 apples</title></svg>'
    assert any(e.startswith("number(s)") for e in check_svg(s, "Count the apples.", "some_lesson"))


def test_every_picture_in_the_app_has_no_hard_failure():
    r = run()
    assert r["pictures_checked"] > 1000 and r["hard_failures"] == 0, r["problems_by_kind"]
    assert not any(k.startswith("number(s)") for k in r["problems_by_kind"]), r["problems_by_kind"]
