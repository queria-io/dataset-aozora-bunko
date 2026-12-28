{# 取得したファイルの記録 #}

select url as source_url, page_url, sha256, bytes, media_type, retrieved_at, etag, last_modified
from {{ ref('raw_catalog_source_file') }}
