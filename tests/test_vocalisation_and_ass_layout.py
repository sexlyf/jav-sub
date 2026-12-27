from __future__ import annotations

from subtitles.ass import DEFAULT_ASS_TEMPLATE, render_ass
from subtitles.english_vocalisation import filter_english_vocalisation_cues


def test_english_vocalisation_filter_removes_short_standalone_fillers() -> None:
    cues = [
        {"start": 0.0, "end": 0.2, "text": "Oh"},
        {"start": 0.4, "end": 0.7, "text": "Yeah yeah"},
        {"start": 0.8, "end": 1.0, "text": "Yeaaah"},
        {"start": 1.0, "end": 1.3, "text": "I really like it"},
        {"start": 2.0, "end": 2.2, "text": "Good"},
        {"start": 3.0, "end": 3.2, "text": "No"},
        {"start": 4.0, "end": 4.2, "text": "Oh こんにちは"},
    ]
    assert [cue["text"] for cue in filter_english_vocalisation_cues(cues)] == [
        "I really like it",
        "Oh こんにちは",
    ]


def test_english_vocalisation_filter_preserves_questions_and_split_sentence_fragments() -> (
    None
):
    cues = [
        {"start": 0.0, "end": 0.2, "text": "Oh?"},
        {"start": 1.0, "end": 1.2, "text": "Yeah", "continues_into_next": True},
        {"start": 1.2, "end": 1.5, "text": "I know", "continues_from_previous": True},
    ]
    assert filter_english_vocalisation_cues(cues) == cues


def test_bilingual_ass_groups_source_before_translation_without_alignment_tags() -> (
    None
):
    cues = [
        {"start": 0.0, "end": 1.0, "text": "First"},
        {"start": 1.0, "end": 2.0, "text": "Second"},
    ]
    rendered, count = render_ass(
        cues,
        ["第一句", "第二句"],
        mode="bilingual",
        source_language="en",
        template=DEFAULT_ASS_TEMPLATE,
    )
    dialogue = [line for line in rendered.splitlines() if line.startswith("Dialogue:")]
    assert [line.split(",", 9)[-1] for line in dialogue] == [
        "First",
        "Second",
        "第一句",
        "第二句",
    ]
    assert "{\\an2}" not in rendered
    assert "{\\an8}" not in rendered
    assert "Style: JP," in rendered and ",2,2,8,10,10,10,1" in rendered
    assert "Style: EN," in rendered and ",2,2,8,10,10,10,1" in rendered
    assert count == 2


def test_dmzj_default_template_preserves_styles_and_expands_filename() -> None:
    rendered, _count = render_ass(
        [{"start": 0.0, "end": 1.0, "text": "Hello"}],
        ["你好"],
        mode="bilingual",
        source_language="en",
        template=DEFAULT_ASS_TEMPLATE,
        filename="sample-video",
    )
    assert "Title: sample-video" in rendered
    assert "Original Script: sample-video" in rendered
    assert "Audio File:" not in rendered
    assert "Video File:" not in rendered
    assert "Style: JP,MS Gothic,38," in rendered
    assert "Style: EN,Arial,42," in rendered
    assert "Style: CN,楷体,60," in rendered
    assert ",1,1.5,0,2,10,10,10,134" in rendered
    assert ",1,2,0,2,10,10,55,134" in rendered
    assert "{filename}" not in rendered

    zh_rendered, _zh_count = render_ass(
        [{"start": 0.0, "end": 1.0, "text": "Hello"}],
        ["你好"],
        mode="zh",
        source_language="en",
        template=DEFAULT_ASS_TEMPLATE,
        filename="sample-video",
    )
    assert "Style: CN,楷体,60," in zh_rendered
    assert ",1,2,0,2,10,10,10,134" in zh_rendered
    assert "Style: JP,MS Gothic,38," in zh_rendered
    assert "Style: EN,Arial,42," in zh_rendered



def test_custom_ass_template_is_preserved_except_chinese_only_margin() -> None:
    custom_template = DEFAULT_ASS_TEMPLATE.replace(
        "Style: CN,楷体,60,&H00FFFFFF,&HF0000000,&H00000000,&H30000000,-1,0,0,0,100,100,0,0,1,2,0,2,10,10,55,134",
        "Style: CN,楷体,60,&H00FFFFFF,&HF0000000,&H00000000,&H30000000,-1,0,0,0,100,100,0,0,1,2,0,2,10,10,77,134",
    )
    cues = [{"start": 0.0, "end": 1.0, "text": "Hello"}]

    bilingual, _ = render_ass(
        cues,
        ["你好"],
        mode="bilingual",
        source_language="en",
        template=custom_template,
        filename="custom-video",
    )
    assert "Title: custom-video" in bilingual
    assert "Original Script: custom-video" in bilingual
    assert ",1,2,0,2,10,10,77,134" in bilingual

    chinese_only, _ = render_ass(
        cues,
        ["你好"],
        mode="zh",
        source_language="en",
        template=custom_template,
        filename="custom-video",
    )
    assert "Title: custom-video" in chinese_only
    assert "Original Script: custom-video" in chinese_only
    assert ",1,2,0,2,10,10,10,134" in chinese_only
    assert "Style: JP,MS Gothic,38," in chinese_only
    assert "Style: EN,Arial,42," in chinese_only
