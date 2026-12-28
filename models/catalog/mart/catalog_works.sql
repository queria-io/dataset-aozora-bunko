{# 作品。1 行が 1 作品 #}

select distinct
    work_id,
    title,
    title_kana,
    title_sort_key,
    subtitle,
    subtitle_kana,
    original_title,
    first_publication,
    ndc_codes,
    is_for_children,
    orthography,
    is_copyrighted,
    published_date,
    updated_date,
    transcriber,
    proofreader,
    text_url,
    text_updated_date,
    html_url,
    html_updated_date,
    source_url
from {{ ref('stg_catalog_works') }}
order by work_id
