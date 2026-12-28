{# 作品一覧の CSV。1 行が 1 作品と 1 人物の組。取得したままの形 #}

select *
from read_csv('data/catalog/works.csv', header = true, all_varchar = true, delim = ',', quote = '"', escape = '"')
