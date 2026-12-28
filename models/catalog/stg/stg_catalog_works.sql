{# 作品と人物の組。空白だけの値は NULL にし、日付と有無を型付けする #}

{% set flag = "case %s when 'あり' then true when 'なし' then false else error('unknown flag: ' || %s) end" %}

with trimmed as (
    select nullif(trim(columns(*), ' 　'), '')
    from {{ ref('raw_catalog_works') }}
)

select
    "作品ID" as work_id,
    "作品名" as title,
    "作品名読み" as title_kana,
    "ソート用読み" as title_sort_key,
    "副題" as subtitle,
    "副題読み" as subtitle_kana,
    "原題" as original_title,
    "初出" as first_publication,
    -- 「NDC K913 K388」。K は児童書の印
    regexp_extract_all("分類番号", 'K?(\d+)', 1) as ndc_codes,
    contains("分類番号", 'K') as is_for_children,
    "文字遣い種別" as orthography,
    {{ flag | replace('%s', '"作品著作権フラグ"') }} as is_copyrighted,
    cast("公開日" as date) as published_date,
    cast("最終更新日" as date) as updated_date,
    "図書カードURL" as source_url,
    "人物ID" as person_id,
    "姓" as family_name,
    "名" as given_name,
    "姓読み" as family_name_kana,
    "名読み" as given_name_kana,
    "姓読みソート用" as family_name_sort_key,
    "名読みソート用" as given_name_sort_key,
    "姓ローマ字" as family_name_en,
    "名ローマ字" as given_name_en,
    "役割フラグ" as role,
    "生年月日" as birth_date,
    "没年月日" as death_date,
    {{ flag | replace('%s', '"人物著作権フラグ"') }} as is_person_copyrighted,
    [
        {% for n in (1, 2) %}
        {
            position: {{ n }},
            title: "底本名{{ n }}",
            publisher: "底本出版社名{{ n }}",
            first_edition: "底本初版発行年{{ n }}",
            input_edition: "入力に使用した版{{ n }}",
            proofread_edition: "校正に使用した版{{ n }}",
            parent_title: "底本の親本名{{ n }}",
            parent_publisher: "底本の親本出版社名{{ n }}",
            parent_first_edition: "底本の親本初版発行年{{ n }}"
        }{{ "," if not loop.last }}
        {% endfor %}
    ] as source_books,
    "入力者" as transcriber,
    "校正者" as proofreader,
    "テキストファイルURL" as text_url,
    cast("テキストファイル最終更新日" as date) as text_updated_date,
    "XHTML/HTMLファイルURL" as html_url,
    cast("XHTML/HTMLファイル最終更新日" as date) as html_updated_date
from trimmed
