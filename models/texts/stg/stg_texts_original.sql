{# 本文の原文 #}

select work_id, original_text, sha256 as source_sha256
from {{ ref('raw_texts_original') }}
