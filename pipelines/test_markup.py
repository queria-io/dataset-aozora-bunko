import pytest

from pipelines.markup import jis_character, plain_text

HEAD = "題名\n著者\n\n" + "-" * 55 + "\n【テキスト中に現れる記号について】\n\n《》：ルビ\n" + "-" * 55 + "\n\n"
FOOT = "\n\n\n底本：「全集」出版社\n入力：入力者\n"


@pytest.mark.parametrize(
    ("marked", "plain"),
    [
        ("郷里｜柳河《やながは》は", "郷里柳河は"),
        ("山［＃「山」に傍点］へ", "山へ"),
        ("［＃「［一］」は底本では「一」］終", "終"),
        ("宇※［＃「土へん＋竒」、第3水準1-15-49］", "宇" + jis_character(1, 15, 49)),
        ("※［＃「魚＋夫」、U+9B96、77-4］釣り", "\u9b96釣り"),
        ("※［＃「宀／婁」、169-下-3］し", "〓し"),
        ("※［＃始め二重山括弧、1-1-52］題※［＃終わり二重山括弧、1-1-53］", "《題》"),
        ("たま／＼、いろ／″＼", "たま〳〵、いろ〴〵"),
        ("〔te^te-a`-te^te〕と〔qu'il〕", "tête-à-têteと〔qu'il〕"),
        ("〔Mu:ller, fac,ade: E'lvas〕", "Müller, façade: Élvas"),
        ("〔一九三七年七月〕", "〔一九三七年七月〕"),
    ],
)
def test_removes_the_markup(marked, plain):
    assert plain_text(HEAD + marked + FOOT) == plain


def test_a_text_without_the_legend():
    assert plain_text("純真\n太宰治\n\n　本文。\n\n　続き。" + FOOT) == "　本文。\n\n　続き。"


def test_a_code_point_that_jis_does_not_define():
    assert jis_character(1, 95, 1) is None
