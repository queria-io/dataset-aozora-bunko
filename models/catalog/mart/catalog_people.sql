{# 作品の著者や翻訳者。1 行が 1 人物 #}

select distinct
    person_id,
    concat_ws(' ', family_name, given_name) as name,
    family_name,
    given_name,
    family_name_kana,
    given_name_kana,
    family_name_sort_key,
    given_name_sort_key,
    family_name_en,
    given_name_en,
    birth_date,
    -- 「紀元前7世紀末」のように西暦の年が無い値は NULL
    try_cast(regexp_extract(birth_date, '^(\d{3,4})(-|$)', 1) as integer) as birth_year,
    death_date,
    try_cast(regexp_extract(death_date, '^(\d{3,4})(-|$)', 1) as integer) as death_year,
    is_person_copyrighted as is_copyrighted,
    'https://www.aozora.gr.jp/index_pages/person' || cast(person_id as integer) || '.html' as source_url
from {{ ref('stg_catalog_works') }}
order by person_id
