-- 冒頭と末尾を除いたときに、本文まで消えていない
select work_id
from {{ ref('texts') }}
where character_count = 0
