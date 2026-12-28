{# 注記とルビを除いた本文 #}

select work_id, text, length(regexp_replace(text, '\s', '', 'g')) as character_count
from {{ ref('raw_texts_plain') }}
