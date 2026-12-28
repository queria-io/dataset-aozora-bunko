{# 本文。1 行が 1 作品。作品 ID の先頭 3 桁ごとに前のバージョンと比べ、変わった分だけを入れ替える #}
{{ config(materialized='incremental', incremental_strategy='replace_partitions', partitioned_by=['work_id_prefix']) }}

select
    work_id,
    works.title,
    plain.text,
    plain.character_count,
    original.original_text,
    works.text_url,
    original.source_sha256,
    works.source_url,
    left(work_id, 3) as work_id_prefix
from {{ ref('stg_texts_original') }} as original
join {{ ref('stg_texts_plain') }} as plain using (work_id)
join {{ ref('catalog_works') }} as works using (work_id)
where not works.is_copyrighted
order by work_id
