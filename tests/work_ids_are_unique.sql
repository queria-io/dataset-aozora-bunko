-- 人物ごとの行をまとめたとき、作品の列の値が行によって食い違わない
select work_id
from {{ ref('catalog_works') }}
group by work_id
having count(*) > 1
