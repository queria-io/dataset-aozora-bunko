{# 作品を入力するときにもとにした本（底本）。1 行が 1 作品の 1 冊 #}

with books as (
    select distinct work_id, source_url, unnest(source_books, recursive := true)
    from {{ ref('stg_catalog_works') }}
)

select
    work_id,
    position,
    title,
    publisher,
    first_edition,
    try_cast(regexp_extract(first_edition, '\d{4}') as integer) as first_edition_year,
    input_edition,
    proofread_edition,
    parent_title,
    parent_publisher,
    parent_first_edition,
    try_cast(regexp_extract(parent_first_edition, '\d{4}') as integer) as parent_first_edition_year,
    source_url
from books
where coalesce(title, parent_title) is not null
order by work_id, position
