-- 底本の名前も親本の名前も無い行に、出版社や発行年だけが書かれていない（あれば source_books から落ちている）
select work_id
from (select work_id, unnest(source_books, recursive := true) from {{ ref('stg_catalog_works') }})
where coalesce(title, parent_title) is null
    and coalesce(publisher, first_edition, input_edition, proofread_edition, parent_publisher, parent_first_edition) is not null
