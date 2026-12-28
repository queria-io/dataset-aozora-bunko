{# 取得したファイルの記録（pipelines/catalog.py が書く） #}

select *
from read_json('data/catalog/source_file.json', columns = {
    url: 'VARCHAR',
    page_url: 'VARCHAR',
    sha256: 'VARCHAR',
    bytes: 'BIGINT',
    media_type: 'VARCHAR',
    retrieved_at: 'TIMESTAMPTZ',
    etag: 'VARCHAR',
    last_modified: 'VARCHAR'
})
