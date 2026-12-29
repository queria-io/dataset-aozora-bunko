-- 冒頭と末尾を除いたときに、本文まで消えていない。「本文はありません」と注記された、題名だけの作品は除く
select work_id
from {{ ref('texts') }}
where character_count = 0 and original_text not like '%本文はありません%'
