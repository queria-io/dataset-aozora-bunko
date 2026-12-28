-- どの作品にも著者がいる
select work_id
from {{ ref('catalog_works') }}
where work_id not in (select work_id from {{ ref('catalog_work_people') }} where role = '著者')
