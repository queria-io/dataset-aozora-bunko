-- 作品ごとの行をまとめたとき、人物の列の値が行によって食い違わない
select person_id
from {{ ref('catalog_people') }}
group by person_id
having count(*) > 1
