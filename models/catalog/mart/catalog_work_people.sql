{# 作品と人物の組。1 行が 1 作品での 1 人物の 1 つの役割 #}

select work_id, person_id, role
from {{ ref('stg_catalog_works') }}
order by work_id, person_id, role
