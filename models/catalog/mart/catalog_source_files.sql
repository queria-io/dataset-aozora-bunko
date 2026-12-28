{# 取得したファイル。1 行が 1 つのファイル #}

select *
from {{ ref('stg_catalog_source_file') }}
order by source_url
