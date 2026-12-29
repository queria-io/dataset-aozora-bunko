{# 取得した本文の原文（pipelines/texts.py が作品ごとに入れ替える） #}

select * from {{ source('source', 'texts') }}
